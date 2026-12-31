# Contributing to volume_control

Thanks for your interest! This is a small learning project, so issues,
questions, and pull requests are all welcome.

## Getting set up

You need Windows (the volume backend uses pycaw/comtypes), Python 3.x, and a
webcam.

```bash
git clone https://github.com/Amirzamani1l/volume_control.git
cd volume_control
pip install -r requirements.txt
python volume_control.py
```

Hold one hand up to the webcam and pinch your thumb and index finger
together or apart to change the volume. Press `Ctrl+C` in the terminal to
stop — there is no quit key yet.

## Ideas that would help

- A quit key (e.g. `q`) and clean camera release on exit
- Volume smoothing so the level doesn't jitter in poor lighting
- A Linux/macOS volume backend behind the same interface
- Command-line options for camera index and the pinch-distance range

## Ground rules

- Keep it simple and readable — this repo doubles as a learning example.
- Test on a real webcam if you can, and say in your PR what you tested
  (OS, Python version, camera) and what you couldn't.
- Don't commit personal photos, videos, or credentials.
