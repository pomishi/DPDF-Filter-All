"""Background mic denoiser: mic -> DPDFNet (ONNX, CPU) -> virtual audio device. Tray icon to toggle/quit."""
import ctypes
import json
import os
import sys
import subprocess
import threading
import time
from pathlib import Path

if getattr(sys, "frozen", False):  # PyInstaller build: use the model bundled next to the exe, never download
    os.environ["DPDFNET_CACHE_DIR"] = sys._MEIPASS

import types

# shortcut: dpdfnet imports librosa only for resampling/offline STFT; we stream at the model's native 48 kHz,
# so a stub saves ~150 MB (numba/llvmlite/sklearn). Remove this if you switch to a 16 kHz model.
sys.modules.setdefault("librosa", types.ModuleType("librosa"))

import numpy as np
import sounddevice as sd
import pystray
from PIL import Image, ImageDraw
import dpdfnet

APP = "DPDF Filter"
CONFIG = Path(os.environ["APPDATA"]) / APP / "config.json"
DEFAULTS = {
    "input": "",  # substring of the real mic name; "" = Windows default mic
    "output": "Voicemeeter Input",  # substring of the virtual device that receives the clean audio
    "model": "dpdfnet2_48khz_hr",  # native 48 kHz: no resampling cost
    "attn_limit_db": 0,  # 0 = full suppression; e.g. 12 keeps a little room noise, sounds more natural
}
SR = 48000
BLOCK = 480  # one 10 ms model hop
MAX_QUEUE = SR // 10  # drop audio if output falls >100 ms behind, so latency can't grow


def fail(msg):
    ctypes.windll.user32.MessageBoxW(None, msg, APP, 0x10)
    sys.exit(1)


def load_config():
    if not CONFIG.exists():
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(DEFAULTS, indent=2), encoding="utf-8")
    return {**DEFAULTS, **json.loads(CONFIG.read_text(encoding="utf-8"))}


def find_device(name, kind):
    """WASAPI device whose name contains `name`; empty name -> Windows default for that kind."""
    wasapi = next(i for i, h in enumerate(sd.query_hostapis()) if "WASAPI" in h["name"])
    if not name:
        return sd.query_hostapis(wasapi)[f"default_{kind}_device"]
    ch = f"max_{kind}_channels"
    for i, d in enumerate(sd.query_devices()):
        if d["hostapi"] == wasapi and d[ch] > 0 and name.lower() in d["name"].lower():
            return i
    fail(f"No {kind} device matching {name!r}.\n\nEdit {CONFIG}")


# virtual devices: reading from one of these would feed the filter its own output
LOOP_NAMES = ("voicemeeter", "cable output", "vb-audio")


def find_mic(name):
    """Real (non-virtual) WASAPI mic: name match, else the Windows default, else the first real mic."""
    wasapi = next(i for i, h in enumerate(sd.query_hostapis()) if "WASAPI" in h["name"])
    real = [i for i, d in enumerate(sd.query_devices())
            if d["hostapi"] == wasapi and d["max_input_channels"] > 0
            and not any(v in d["name"].lower() for v in LOOP_NAMES)]
    if not real:
        fail(f"No real microphone found.\n\nPlug one in, then use Reload settings.")
    named = [i for i in real if name and name.lower() in sd.query_devices(i)["name"].lower()]
    default = sd.query_hostapis(wasapi)["default_input_device"]
    return (named or [default if default in real else real[0]])[0]


class Filter:
    def __init__(self, cfg):
        self.enabled = True
        self.enhancer = dpdfnet.StreamEnhancer(model=cfg["model"])
        # attenuation limit: mix some dry signal back in (same formula as DeepFilter's atten_lim)
        lim = float(cfg["attn_limit_db"])
        self.dry = 10 ** (-lim / 20) if lim > 0 else 0.0
        self.delay = np.zeros(4 * BLOCK, np.float32)  # dry signal, delayed to match the model's 4-hop (40 ms) lag
        self.buf = np.zeros(0, np.float32)
        self.lock = threading.Lock()
        out_dev = find_device(cfg["output"], "output")
        self.out_ch = sd.query_devices(out_dev)["max_output_channels"]
        in_dev = find_mic(cfg["input"])
        self.inp = sd.InputStream(device=in_dev, samplerate=SR, blocksize=BLOCK,
                                  channels=1, dtype="float32", latency="low", callback=self.on_input)
        self.out = sd.OutputStream(device=out_dev, samplerate=SR, blocksize=BLOCK,
                                   channels=self.out_ch, dtype="float32", latency="low", callback=self.on_output)

    def on_input(self, indata, frames, t, status):
        x = indata[:, 0].copy()
        y = self.enhancer.process(x, sample_rate=SR)  # keep running even when bypassed so RNN state stays warm
        self.delay = np.concatenate([self.delay, x])
        dry, self.delay = self.delay[:len(y)], self.delay[len(y):]
        if not self.enabled:
            y = dry
        elif self.dry:
            y = (1 - self.dry) * y + self.dry * dry
        with self.lock:
            self.buf = np.concatenate([self.buf, y])[-MAX_QUEUE:]

    def on_output(self, outdata, frames, t, status):
        with self.lock:
            n = min(frames, len(self.buf))
            out, self.buf = self.buf[:n], self.buf[n:]
        outdata[:n] = out[:, None]  # same mono signal on every channel
        outdata[n:] = 0.0

    def start(self):
        self.out.start()
        self.inp.start()

    def stop(self):
        self.inp.close()
        self.out.close()


def voicemeeter_pids():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                         creationflags=subprocess.CREATE_NO_WINDOW).stdout
    return {line.split('","')[1] for line in out.splitlines() if line.lower().startswith('"voicemeeter')}


def icon_image(on):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    color = (46, 204, 113) if on else (127, 140, 141)
    d.rounded_rectangle((22, 6, 42, 40), radius=10, fill=color)  # mic capsule
    d.arc((14, 18, 50, 50), 0, 180, fill=color, width=5)
    d.line((32, 50, 32, 60), fill=color, width=5)
    return img


def main():
    state = {"f": Filter(load_config())}
    state["f"].start()

    def refresh(icon):
        on = state["f"].enabled
        icon.icon = icon_image(on)
        icon.title = f"{APP}: " + ("on" if on else "bypassed")

    def toggle(icon, _):
        state["f"].enabled = not state["f"].enabled
        refresh(icon)

    def reload(icon, _=None):
        with reload_lock:
            enabled = state["f"].enabled
            state["f"].stop()
            sd._terminate()  # re-scan audio devices; PortAudio caches the list from startup
            sd._initialize()
            state["f"] = Filter(load_config())
            state["f"].enabled = enabled
            state["f"].start()
            refresh(icon)

    def watch_voicemeeter(icon):
        # Voicemeeter recreates its virtual devices when it (re)starts, e.g. after us at boot,
        # which leaves our stream silently writing nowhere. Reconnect whenever its process changes.
        seen = voicemeeter_pids()
        while True:
            time.sleep(5)
            now = voicemeeter_pids()
            if now != seen and now:
                time.sleep(3)  # let its audio engine come up
                reload(icon)
            seen = now

    def quit_(icon, _):
        state["f"].stop()
        icon.stop()

    reload_lock = threading.Lock()
    icon = pystray.Icon(
        "dpdf_filter", icon_image(True), f"{APP}: on",
        menu=pystray.Menu(
            pystray.MenuItem("Noise filter enabled", toggle, checked=lambda _: state["f"].enabled, default=True),
            pystray.MenuItem("Edit settings", lambda *_: os.startfile(CONFIG)),
            pystray.MenuItem("Reload settings", reload),
            pystray.MenuItem("Quit", quit_),
        ),
    )
    threading.Thread(target=watch_voicemeeter, args=(icon,), daemon=True).start()
    icon.run()


if __name__ == "__main__":
    sys.exit(main())
