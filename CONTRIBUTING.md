# Contributing to volume_control

Thanks for your interest! This is a small learning project, so issues,
questions, and pull requests are all welcome.

## Getting set up

To run the app you need Windows (the volume backend uses
pycaw/comtypes), Python 3.10/3.11, and a webcam:

```bash
git clone https://github.com/Amirzamani1l/volume_control.git
cd volume_control
python -m venv venv
.\venv\Scripts\activate        # Windows PowerShell
pip install -r requirements.txt
python volume_control.py
```

Hold one hand up to the webcam and pinch your thumb and index finger
together or apart to change the volume. Press `q` or `Esc` in the
preview window to quit.

## Tests

The pinch→volume mapping in `volume_mapping.py` is pure Python with no
third-party dependencies, so its tests run on any OS, no webcam needed:

```bash
python -m unittest discover -s tests -v
```

CI runs these tests on Python 3.10–3.12 for every pull request. If you
change mapping behaviour, add or update a test.

## Ideas that would help

- A Linux/macOS volume backend behind the same interface
- Migrating from MediaPipe's legacy `mp.solutions` API to the Tasks API
- A mute toggle gesture

## Ground rules

- Keep it simple and readable — this repo doubles as a learning example.
- Test on a real webcam if you can, and say in your PR what you tested
  (OS, Python version, camera) and what you couldn't.
- Don't commit personal photos, videos, or credentials.
