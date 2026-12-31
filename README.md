# Volume Control using OpenCV | Python

![Concept illustration of hand-gesture volume control](docs/assets/volume_control-concept.svg)

*Concept illustration — not a screenshot.*

## Overview

This project is a simple implementation of a hand gesture-based volume
control system using Python, OpenCV, and MediaPipe. The program detects a
hand in your webcam feed and adjusts the Windows system volume based on the
distance between your thumb tip and index fingertip: pinch them together for
quiet, spread them apart for loud. It serves as a small, readable introduction
to computer vision and gesture recognition.

## Features

- **Real-time hand tracking:** MediaPipe Hands detects up to one hand in the
  webcam feed and draws its landmarks on screen.
- **Pinch-to-volume control:** the thumb–index distance (mapped from
  50–300 px by default, adjustable) is smoothed, converted to the system
  volume range, and applied live via pycaw.
- **On-screen feedback:** hand landmarks, a volume bar, percentage
  readout, and FPS counter are drawn over the video; the midpoint marker
  turns green at the minimum-distance (quietest) end of the range.
- **Tested mapping logic:** the pinch→volume conversion lives in
  `volume_mapping.py` with unit tests that run anywhere — no webcam or
  Windows needed (`python -m unittest discover -s tests`).

## Requirements

- Windows (volume control uses pycaw/comtypes, which talk to the Windows
  audio API)
- Python 3.10 or 3.11 recommended (the pinned MediaPipe 0.10.13 ships
  wheels for Python 3.9–3.12)
- A webcam
- OpenCV, NumPy, MediaPipe, pycaw, comtypes (versions pinned in
  `requirements.txt` — newer MediaPipe releases dropped the legacy
  `mp.solutions` API this project uses, so don't upgrade it casually)

## Quickstart

```bash
git clone https://github.com/Amirzamani1l/volume_control.git
cd volume_control
python -m venv venv
.\venv\Scripts\activate        # Windows PowerShell
pip install -r requirements.txt
python volume_control.py
```

Hold one hand up to the webcam and move your thumb and index finger apart
or together to raise or lower the volume. Press `q` or `Esc` in the
preview window to quit (the camera is released cleanly).

Options:

```bash
python volume_control.py --camera 1            # use a different webcam
python volume_control.py --min-distance 40 --max-distance 250
```

`--min-distance`/`--max-distance` set the pinch distance in pixels mapped
to minimum/maximum volume — tune them if you sit closer to or farther
from the camera than usual. Run `python volume_control.py --help` for
details; `--help` works even without the Windows dependencies installed.

## How it works

1. OpenCV captures 640×480 frames from the webcam (`--camera`, default 0).
2. MediaPipe Hands (`max_num_hands=1`) finds the hand landmarks in each frame.
3. The distance between landmark 4 (thumb tip) and landmark 8 (index tip)
   is measured in pixels, exponentially smoothed, and mapped from
   50–300 px (configurable) onto the speaker's volume range by the pure
   functions in `volume_mapping.py`.
4. pycaw sets the master volume level, and the bar/percentage overlay is
   redrawn.

## Troubleshooting

- **`Could not open webcam 0`** — another app (Teams, Zoom, the Camera
  app) may be holding the camera; close it, or try `--camera 1` for a
  second camera.
- **`AttributeError: module 'mediapipe' has no attribute 'solutions'`** —
  a newer MediaPipe got installed. Reinstall the pinned versions:
  `pip install -r requirements.txt` in a clean venv.
- **`A module that was compiled using NumPy 1.x cannot be run in NumPy
  2.x`** — same fix: the pins in `requirements.txt` (NumPy 1.26.4,
  OpenCV < 4.12) keep the combination compatible.
- **Volume barely moves / maxes out too easily** — you are probably
  sitting closer to or farther from the camera than the default range
  assumes; adjust `--min-distance` / `--max-distance`.
- **Jitter in poor lighting** — tracking noise is smoothed, but even,
  front lighting still helps a lot.

## Limitations

- **Windows only.** pycaw and comtypes do not work on Linux or macOS
  (the unit tests do run anywhere).
- **One hand at a time**, and the volume follows your pinch whenever a
  hand is in frame — move your hand out of view or press `q` to stop.
- **Distance depends on how far you sit from the camera** — tune
  `--min-distance`/`--max-distance` for your setup.
- Uses MediaPipe's legacy `mp.solutions.hands` API, pinned to
  MediaPipe 0.10.13; migrating to the MediaPipe Tasks API is future work.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
A Linux/macOS volume backend or a MediaPipe Tasks API migration would be
great additions.

If this project helped you learn gesture recognition, a ⭐ on the repo helps
other people find it.

## License

MIT — see [LICENSE](LICENSE).
