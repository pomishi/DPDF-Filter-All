<h1 align="center">DPDF Filter</h1>

<p align="center">
  <strong>Real-time AI noise removal for your microphone on Windows.</strong><br>
  Runs in the system tray and works with Discord, OBS, Teams, Zoom and games.
</p>

<p align="center">
  <a href="https://github.com/pomishi/DPDF-Filter-All/releases/latest"><img src="https://img.shields.io/github/v/release/pomishi/DPDF-Filter-All?style=flat-square&label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=flat-square" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/audio-48%20kHz-2ea44f?style=flat-square" alt="48 kHz audio">
  <a href="https://github.com/ceva-ip/DPDFNet"><img src="https://img.shields.io/badge/model-DPDFNet-6f42c1?style=flat-square" alt="DPDFNet model"></a>
</p>

<p align="center">
  <a href="https://github.com/pomishi/DPDF-Filter-All/releases/latest"><strong>Download</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="https://pomishi.github.io/DPDF-Filter-All/"><strong>Audio examples</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="#setup"><strong>Setup</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="#troubleshooting"><strong>Troubleshooting</strong></a>
</p>

<p align="center">
  <a href="https://pomishi.github.io/DPDF-Filter-All/"><img src="docs/img/1.png" alt="Spectrogram of a noisy recording next to the same recording cleaned by DPDF Filter"></a>
</p>

DPDF Filter cleans your microphone with the [DPDFNet](https://github.com/ceva-ip/DPDFNet) speech-enhancement network and sends the result to a virtual microphone that any app can use. All processing happens on your PC.

## Hear the difference

**[Listen to the examples in your browser](https://pomishi.github.io/DPDF-Filter-All/)**, or download the clips below. They are real recordings processed with the same model and 10 ms streaming the app uses.

| Example | Background before | Background after | Reduction | Audio |
| --- | :---: | :---: | :---: | :---: |
| Loud broadband noise | −34 dBFS | −72 dBFS | **38 dB** | [before](docs/audio/1-before.flac) · [after](docs/audio/1-after.flac) |
| Low rumble and clicks | −31 dBFS | −65 dBFS | **34 dB** | [before](docs/audio/2-before.flac) · [after](docs/audio/2-after.flac) |
| Mixed background sounds | −29 dBFS | −48 dBFS | **19 dB** | [before](docs/audio/3-before.flac) · [after](docs/audio/3-after.flac) |
| Hard case: noise covers the voice | −26 dBFS | −38 dBFS | **12 dB** | [before](docs/audio/4-before.flac) · [after](docs/audio/4-after.flac) |

<details>
<summary><strong>More spectrograms</strong></summary>

**Low rumble and clicks**
![Low rumble and clicks, before and after](docs/img/2.png)

**Mixed background sounds**
![Mixed background sounds, before and after](docs/img/3.png)

**Hard case: noise covers the voice.** The noise is strongly reduced, but the voice loses some high-frequency detail.
![Very loud noise, before and after](docs/img/4.png)

</details>

<sub>Background level is the average of the quietest 15% of 20 ms frames in each clip. These are four selected clips, not a benchmark; for benchmark results see the <a href="https://arxiv.org/abs/2512.16420">DPDFNet paper</a>.</sub>

## Features

- **Full-band voice:** runs natively at 48 kHz, with no resampling.
- **Private and offline:** the model is included in the installer, and audio never leaves your PC.
- **No GPU needed:** runs on a single CPU thread.
- **Out of the way:** lives in the system tray and can start with Windows.
- **One-click bypass:** turn the filter off without changing your audio routing.
- **Self-healing routing:** reconnects when Voicemeeter starts or restarts.

| Performance | Value |
| --- | --- |
| CPU | About 13% of one core on the development PC |
| Memory | About 100 MB |
| Added delay | 50–60 ms from the model, plus Windows audio buffering |

## Install

You need Windows 10 or 11 and a free virtual audio driver, because Windows does not let ordinary apps create a microphone:

- [Voicemeeter Banana](https://vb-audio.com/Voicemeeter/banana.htm), if you also want to mix audio
- [VB-Cable](https://vb-audio.com/Cable/), if you only need a virtual microphone

Then:

1. Download `DPDF-Filter-Setup.exe` from the [latest release](https://github.com/pomishi/DPDF-Filter-All/releases/latest).
2. Run it. Administrator rights are not needed.
3. Follow the [setup](#setup) for your audio driver.

> [!NOTE]
> The installer is not code-signed, so Windows SmartScreen may show a warning. To continue, choose **More info → Run anyway**.

To uninstall, go to **Settings → Apps → Installed apps**. Your settings in `%APPDATA%\DPDF Filter` are kept.

## Setup

```mermaid
flowchart LR
    A[Your microphone] --> B[DPDF Filter]
    B --> C[Voicemeeter or VB-Cable]
    C --> D[Discord, OBS, Teams, games]
```

### Option A: Voicemeeter Banana

By default DPDF Filter sends clean audio to **Voicemeeter Input** (the first *Virtual Input* strip).

| Voicemeeter strip | A1 (your headphones) | B1 (virtual mic) | Why |
| --- | :---: | :---: | --- |
| **Stereo Input with your real mic** | off | **off** | The raw mic must not reach B1, or the noise comes back. |
| **Voicemeeter Input** (DPDF Filter output) | **off** | **on** | Clean voice goes to the virtual mic only, so you don't hear yourself. |
| **Voicemeeter AUX** (Windows sound, if that's your default playback) | **on** | off | You keep hearing your PC. |

Then in **Discord / OBS / Teams / Zoom**, choose **`Voicemeeter Out B1`** as the microphone.

> [!NOTE]
> DPDF Filter never records from a Voicemeeter/VB-Cable device, because that would feed its own output back into it. If your Windows *default recording device* is virtual (e.g. `Voicemeeter Out B1`), it picks the first real microphone instead. To choose a specific one, set `"input"` (see below).

### Option B: VB-Cable

1. Install VB-Cable and restart your PC.
2. Start DPDF Filter once. If Voicemeeter is not installed, it shows a "No output device" message and closes. This is expected, and it creates the settings file.
3. Press `Win + R`, open `%APPDATA%\DPDF Filter\config.json`, and set `"output": "CABLE Input"`.
4. Start DPDF Filter again from the Start menu.
5. In your apps, choose **`CABLE Output`** as the microphone.

## Settings

Tray icon → **Edit settings** opens `%APPDATA%\DPDF Filter\config.json`. After saving, use tray icon → **Reload settings**.

```json
{
  "input": "",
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
| `attn_limit_db` | Noise reduction strength. `0` = remove as much noise as possible. `12`–`20` = leave a little background so the voice sounds more natural. |

Device names are matched against **Windows WASAPI** devices. They appear in *Sound settings → Input / Output*.

## Tray menu

| Item | Action |
| --- | --- |
| **Noise filter enabled** (also a left click) | Turn the filter on or off. When off (grey icon) your raw mic passes through, so the routing keeps working. |
| **Edit settings** | Opens `config.json`. |
| **Reload settings** | Applies `config.json` without restarting. |
| **Quit** | Stops the filter. |

## Troubleshooting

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

## Build from source

You need Python 3.12 and [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`winget install JRSoftware.InnoSetup`).

```powershell
git clone https://github.com/pomishi/DPDF-Filter-All
cd DPDF-Filter-All
.\build.ps1
```

The installer is written to `Output\DPDF-Filter-Setup.exe`. To run the app without building it:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pythonw dpdf_filter.py
```

<details>
<summary><strong>How it works</strong></summary>

The app captures audio at 48 kHz in 10 ms blocks. Each block goes through DPDFNet's causal streaming transform and the ONNX model, which keeps its state between blocks. An output buffer capped at 100 ms separates capture from playback, so delay cannot build up. The model keeps running while bypassed, so turning the filter back on is immediate.

| File | Purpose |
| --- | --- |
| `dpdf_filter.py` | Audio pipeline and tray app |
| `installer.iss` | Inno Setup installer |
| `build.ps1` | Builds the app and the installer |
| `docs/` | Audio examples page |

</details>

## License

DPDF Filter is released under the [MIT License](LICENSE). The DPDFNet model and the audio examples keep their own licenses, listed below.

## Credits

- **Model:** [DPDFNet](https://github.com/ceva-ip/DPDFNet) by Ceva ([paper](https://arxiv.org/abs/2512.16420)), [Apache License 2.0](licenses/DPDFNet-LICENSE.txt). DPDF Filter is an independent project, not affiliated with Ceva.
- **Libraries:** [ONNX Runtime](https://onnxruntime.ai/), [sounddevice](https://python-sounddevice.readthedocs.io/) and [pystray](https://github.com/moses-palmer/pystray).
- **Audio examples:** Valentini-Botinhao, C. (2017), [Noisy speech database for training speech enhancement algorithms and TTS models](https://doi.org/10.7488/ds/2117), University of Edinburgh, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The "after" clips are modified by DPDF Filter.
