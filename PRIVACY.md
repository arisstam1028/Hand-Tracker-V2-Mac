# Privacy

Hand Tracker V2 uses your webcam to identify hand landmarks and convert gestures into local keyboard and mouse actions.

## What The App Does

- Opens the selected webcam.
- Runs hand detection locally on your computer.
- Sends local keyboard and mouse actions when enabled.
- Writes local diagnostic logs.

## What The App Does Not Do

- It does not upload camera frames.
- It does not save video recordings by default.
- It does not require an account.
- It does not use cloud APIs.

## Logs

Logs are stored at:

```text
%LOCALAPPDATA%\HandTrackerV2\logs
```

Logs are intended for diagnostics and should not contain camera images.
