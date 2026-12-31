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
  50–300 px) is converted to the system volume range and applied live via
  pycaw.
- **On-screen feedback:** a volume bar, percentage readout, and FPS counter
  are drawn over the video; the midpoint marker turns green at minimum
  distance (muted end of the range).

## Requirements

- Windows (volume control uses pycaw/comtypes, which talk to the Windows
  audio API)
- Python 3.x
- A webcam
- OpenCV, NumPy, MediaPipe, pycaw, comtypes

Install the packages with pip:

```bash
pip install opencv-python numpy mediapipe pycaw comtypes
```

or, from a clone of this repo:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python volume_control.py
```

Hold one hand up to the webcam and move your thumb and index finger apart or
together to raise or lower the volume. There is no built-in quit key yet —
press `Ctrl+C` in the terminal to stop the program.

## How it works

1. OpenCV captures 640×480 frames from the default webcam (`VideoCapture(0)`).
2. MediaPipe Hands (`max_num_hands=1`) finds the hand landmarks in each frame.
3. The distance between landmark 4 (thumb tip) and landmark 8 (index tip) is
   measured in pixels and mapped with `numpy.interp` from 50–300 px onto the
   speaker's volume range.
4. pycaw sets the master volume level, and the bar/percentage overlay is
   redrawn.

## Limitations

- **Windows only.** pycaw and comtypes do not work on Linux or macOS.
- **One hand, default webcam.** Only the first camera and a single hand are
  handled; there are no command-line options yet.
- **No quit key or smoothing.** Volume follows the raw pinch distance, so it
  can jitter a little in poor lighting; stop the program with `Ctrl+C`.
- **Distance depends on how far you sit from the camera** — the 50–300 px
  range is fixed in the code, so you may want to tune it for your setup.
- Uses MediaPipe's `mp.solutions.hands` API; if your installed MediaPipe
  version no longer provides it, pin an older MediaPipe release.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
A Linux/macOS volume backend and a quit key would be great first additions.

If this project helped you learn gesture recognition, a ⭐ on the repo helps
other people find it.

## License

MIT — see [LICENSE](LICENSE).
