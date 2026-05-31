# Release Checklist

1. Update `hand_tracker/__init__.py` version.
2. Update `pyproject.toml` version.
3. Run:

```powershell
.\scripts\build.ps1
```

4. Test `dist\HandTrackerV2\HandTrackerV2.exe`.
5. Confirm the app starts paused.
6. Confirm camera selection works.
7. Confirm the model file is bundled.
8. Confirm emergency controls:

- `P` pauses and resumes control.
- `Q` or `Esc` exits.
- Moving the mouse to a screen corner triggers PyAutoGUI failsafe.

9. Scan the release ZIP with Microsoft Defender.
10. Publish the ZIP and SHA256 file from `release\`.

## Optional Public Release Steps

- Buy/use a code-signing certificate.
- Sign `dist\HandTrackerV2\HandTrackerV2.exe`.
- Build an installer with Inno Setup or WiX.
- Publish `SECURITY.md` and `PRIVACY.md` with the download.
