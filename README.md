# Hand Tracker V2

Webcam hand tracking for controlling a Windows computer from a distance.

## Plan

1. `main.py` starts the app through a small CLI.
2. `hand_tracker/config.py` keeps tunable settings in one place.
3. `hand_tracker/camera.py` owns webcam capture and mirroring.
4. `hand_tracker/tracker.py` wraps MediaPipe hand landmark detection.
5. `hand_tracker/landmarks.py` defines hand point names and geometry helpers.
6. `hand_tracker/gestures.py` turns landmarks into intent: move, click, right-click, scroll.
7. `hand_tracker/smoothing.py` reduces cursor jitter.
8. `hand_tracker/controller.py` converts gestures into Windows mouse actions through PyAutoGUI.
9. `hand_tracker/overlay.py` draws live status and landmarks on the preview.
10. `hand_tracker/app.py` runs the camera, tracking, gesture, control, and UI loop together.

## Install

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The checked-in runtime expects this model file:

```text
models\hand_landmarker.task
```

If it is missing, download it from:

```text
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
```

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

The app starts paused by default. Press `P` or use the pause gesture to enable/disable computer control. Press `Q` or `Esc` to quit.

To start active immediately during development:

```powershell
.\.venv\Scripts\python.exe main.py --start-active
```

## Current gestures

- Open palm: move cursor.
- Open palm with thumb and index pinched briefly: left click.
- Open palm with thumb and index pinched and held: drag. Release the pinch to drop.
- Open palm with thumb and middle pinched: right click.
- Index finger only: double-click.
- Peace sign held high: keep scrolling up.
- Peace sign held low: keep scrolling down.
- Rock sign, hand on left side: previous browser tab. Hold to keep switching every 500 ms.
- Rock sign, hand on right side: next browser tab. Hold to keep switching every 500 ms.
- Three fingers up, hand on left side: previous application. Hold to keep switching every 500 ms.
- Three fingers up, hand on right side: next application. Hold to keep switching every 500 ms.
- Thumb and pinky only: pause or resume the hand tracker app.
- Thumb, index, and middle only: pause or resume the active media/application.
- Pinky only: toggle video fullscreen in apps like YouTube.
- Thumb only up: volume up.
- Thumb only down: volume down.
- Both open palms far apart: zoom in. Hold to keep zooming.
- Both open palms close together: zoom out. Hold to keep zooming.
- Both fists: show desktop.
- Both index fingers only: take a screenshot.
- Fist or unclear hand shape: idle.

PyAutoGUI failsafe is enabled. Moving the mouse to a screen corner can stop PyAutoGUI actions if something goes wrong.

## Build A Downloadable App

Install build tools and create a release ZIP:

```powershell
.\scripts\build.ps1
```

The downloadable app is created at:

```text
release\HandTrackerV2-0.1.0-windows.zip
```

The runnable packaged app folder is:

```text
dist\HandTrackerV2
```

Run the packaged app with:

```powershell
.\dist\HandTrackerV2\HandTrackerV2.exe
```

## Updating The App

1. Edit the code.
2. Update the version in `hand_tracker\__init__.py`.
3. Update the version in `pyproject.toml`.
4. Run:

```powershell
.\scripts\build.ps1
```

5. Share the new ZIP from `release\`.

## Logs

Runtime logs are written locally:

```text
%LOCALAPPDATA%\HandTrackerV2\logs\hand-tracker.log
```

## Distribution Notes

Before sharing publicly, read:

- `SECURITY.md`
- `PRIVACY.md`
- `RELEASE_CHECKLIST.md`
- `THIRD_PARTY_NOTICES.md`
