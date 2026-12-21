<h1 align="center">🎙️ DPDF Filter</h1>

<p align="center">
  <strong>Real-time AI noise removal for your microphone on Windows.</strong><br>
  Runs quietly in the system tray, starts with Windows, and works with any app: Discord, OBS, Teams, Zoom, games.
</p>

<p align="center">
  <a href="https://github.com/blockdev2/DPDF-Filter-All/releases/latest"><img src="https://img.shields.io/github/v/release/blockdev2/DPDF-Filter-All?style=for-the-badge&label=Download" alt="Download"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows" alt="Windows 10 | 11">
  <img src="https://img.shields.io/badge/Model-DPDFNet-6f42c1?style=for-the-badge" alt="DPDFNet">
</p>

---

DPDF Filter captures your real microphone, cleans it with the **[DPDFNet](https://github.com/ceva-ip/DPDFNet)** speech-enhancement neural network, and sends the clean voice to a virtual audio device (Voicemeeter or VB-Cable). Keyboard clicks, fans, traffic, dogs and room hum are removed; your voice stays.

## ✨ Features

- **Neural noise suppression**: uses the 48 kHz `dpdfnet2_48khz_hr` model, full-band audio, no resampling.
- **Lightweight**: about 15% of one CPU core and about 100 MB of RAM. No GPU needed.
- **Low latency**: about 20–30 ms end to end, fine for voice chat and streaming.
- **Runs in the background**: a tray icon only, no windows. Starts automatically when you sign in.
- **One-click bypass**: click the tray icon to turn the filter on or off without breaking your audio routing.
- **Adjustable strength**: keep a little natural room sound, or remove everything.
- **Offline**: the model ships inside the installer. Nothing is downloaded or sent anywhere.

## 📥 Install

1. Download **`DPDF-Filter-Setup.exe`** from the [latest release](https://github.com/blockdev2/DPDF-Filter-All/releases/latest).
2. Run it. No administrator rights are needed: it installs to `%LOCALAPPDATA%\Programs\DPDF Filter`.
3. Leave **"Start DPDF Filter automatically when I sign in to Windows"** checked.
4. Finish. A green 🎙️ microphone icon appears in the system tray (next to the clock; it may be hidden under the `^` arrow).

> Windows SmartScreen may warn about an unknown publisher because the installer is not code-signed. Click **More info → Run anyway**.

**Uninstall:** *Settings → Apps → Installed apps → DPDF Filter → Uninstall*. Your settings in `%APPDATA%\DPDF Filter` are kept.

## 🔌 How the audio flows

```
 Real mic  ──►  DPDF Filter (DPDFNet)  ──►  Virtual input device  ──►  Virtual output = "microphone" for your apps
 (fifine,          denoise in real time        e.g. "Voicemeeter Input"      e.g. "Voicemeeter Out B1"
  headset...)                                                               (selected in Discord / OBS / ...)
```

Windows does not let a normal app create a new microphone, so DPDF Filter needs a free virtual audio driver:

- **[Voicemeeter Banana](https://vb-audio.com/Voicemeeter/banana.htm)** (recommended if you already mix audio), or
- **[VB-Cable](https://vb-audio.com/Cable/)** (simplest: one virtual cable).

## ⚙️ Setup

### Option A: Voicemeeter Banana

By default DPDF Filter sends clean audio to **Voicemeeter Input** (the first *Virtual Input* strip).

| Voicemeeter strip | A1 (your headphones) | B1 (virtual mic) | Why |
| --- | :---: | :---: | --- |
| **Stereo Input with your real mic** | off | **off** | The raw mic must not reach B1, or the noise comes back. |
| **Voicemeeter Input** (DPDF Filter output) | **off** | **on** | Clean voice goes to the virtual mic only, so you don't hear yourself. |
| **Voicemeeter AUX** (Windows sound, if that's your default playback) | **on** | off | You keep hearing your PC. |

Then in **Discord / OBS / Teams / Zoom**, choose **`Voicemeeter Out B1`** as the microphone.

> ℹ️ DPDF Filter never records from a Voicemeeter/VB-Cable device, because that would feed its own output back into it. If your Windows *default recording device* is virtual (e.g. `Voicemeeter Out B1`), it picks the first real microphone instead. To choose a specific one, set `"input"` (see below).

### Option B: VB-Cable

1. Install VB-Cable and reboot.
2. Open the settings (tray icon → **Edit settings**) and set `"output": "CABLE Input"`.
3. Tray icon → **Reload settings**.
4. In your apps, choose **`CABLE Output`** as the microphone.

## 🛠️ Settings

Tray icon → **Edit settings** opens `%APPDATA%\DPDF Filter\config.json`. After saving, use tray icon → **Reload settings**.

```json
{
  "input": "fifine",
  "output": "Voicemeeter Input",
  "model": "dpdfnet2_48khz_hr",
  "attn_limit_db": 0
}
```

| Key | What it does |
| --- | --- |
| `input` | Part of your **real** microphone's name, case-insensitive (e.g. `"fifine"`, `"PRO X"`, `"Blue Yeti"`). Empty `""` (or a name that isn't found) uses the Windows default recording device, or the first real microphone if the default is virtual. |
| `output` | Part of the virtual device that receives the clean audio (e.g. `"Voicemeeter Input"`, `"Voicemeeter AUX Input"`, `"CABLE Input"`). |
| `model` | Neural model. Keep `dpdfnet2_48khz_hr`: it is the one bundled in the installer. |
| `attn_limit_db` | Noise reduction strength. `0` = remove as much noise as possible. `12`–`20` = leave a little background so the voice sounds more natural (try this if your voice sounds cut or robotic). |

Device names are matched against **Windows WASAPI** devices. They appear in *Sound settings → Input / Output*.

## 🖱️ Tray menu

| Item | Action |
| --- | --- |
| **Noise filter enabled** (also a left click) | Turn the filter on or off. When off (grey icon) your raw mic passes through, so the routing keeps working. |
| **Edit settings** | Opens `config.json`. |
| **Reload settings** | Applies `config.json` without restarting. |
| **Quit** | Stops the filter. |

## ❓ Troubleshooting

| Problem | Fix |
| --- | --- |
| I hear myself | In Voicemeeter, turn **A1 off** on the strip that receives DPDF Filter (`Voicemeeter Input`). |
| Others hear noise anyway | The raw mic is also reaching B1: turn **B1 off** on your real mic's strip. Check that your app uses `Voicemeeter Out B1`. |
| Voice sounds cut or robotic | Set `"attn_limit_db": 12` and reload. |
| Voice too quiet | Raise the fader of the `Voicemeeter Input` strip, or raise the mic level in Windows sound settings. |
| "No output device matching..." | The `output` name in `config.json` doesn't match. Copy part of the exact name from Windows sound settings. |
| Wrong microphone is used | Set `"input"` to part of your mic's name and reload. |
| Mic unplugged or replugged | Tray icon → **Reload settings**. |
| No voice on B1 after a reboot | Fixed in v1.0.2: DPDF Filter reconnects automatically when Voicemeeter starts or restarts. On older versions, use **Reload settings**. |

## 🧱 Build from source

Requirements: Windows, Python 3.12, and [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`winget install JRSoftware.InnoSetup`).

```powershell
git clone https://github.com/blockdev2/DPDF-Filter-All
cd DPDF-Filter-All
.\build.ps1          # produces Output\DPDF-Filter-Setup.exe
```

Run without building:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pythonw dpdf_filter.py
```

### Project layout

| File | Purpose |
| --- | --- |
| `dpdf_filter.py` | The app: audio capture → DPDFNet streaming inference (ONNX Runtime, 1 CPU thread) → virtual device, plus the tray icon. |
| `installer.iss` | Inno Setup script (per-user install, startup shortcut, uninstaller). |
| `build.ps1` | One-command build of the exe and installer. |
| `icon.ico` | Tray and installer icon. |

### How it works

Audio is captured at 48 kHz in 10 ms blocks (480 samples). Each block goes through DPDFNet's causal streaming STFT and the ONNX model, keeping the recurrent state between blocks, and comes out as 10 ms of clean audio one window later. A small output buffer, capped at 100 ms, separates capture from playback, so latency can never build up. When the filter is bypassed the model keeps running, so turning it back on is instant and glitch-free.

## 🙏 Credits & license

- Speech enhancement model: **[DPDFNet](https://github.com/ceva-ip/DPDFNet)** by CEVA ([paper](https://arxiv.org/abs/2512.16420)), Apache License 2.0. The installer redistributes the `dpdfnet2_48khz_hr` ONNX model unmodified.
- Inference: [ONNX Runtime](https://onnxruntime.ai/). Audio I/O: [sounddevice](https://python-sounddevice.readthedocs.io/). Tray: [pystray](https://github.com/moses-palmer/pystray).
- Virtual audio: [VB-Audio](https://vb-audio.com/) Voicemeeter / VB-Cable (installed separately, not included).
