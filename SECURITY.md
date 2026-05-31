# Security

Hand Tracker V2 controls the local Windows desktop through webcam gestures. Treat it like any other input automation tool.

## Current Security Posture

- Camera frames are processed locally.
- Camera frames are not saved by default.
- Camera frames are not transmitted by the app.
- The app does not require administrator privileges.
- Computer control starts paused by default.
- PyAutoGUI failsafe remains enabled.
- Mouse buttons are released when the app is paused, reset, or closed through the normal app path.
- Runtime logs are written locally under `%LOCALAPPDATA%\HandTrackerV2\logs`.

## Before Public Distribution

- Code-sign the final executable or installer.
- Scan the release ZIP/executable with Microsoft Defender or your malware scanner.
- Keep dependency versions pinned and update them deliberately.
- Publish SHA256 checksums next to each release.
- Avoid adding telemetry unless it is opt-in and documented.

## Reporting Issues

For now, track issues locally in your project notes or repository issue tracker once you publish the project.
