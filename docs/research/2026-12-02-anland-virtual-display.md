# CarryOS — Plasma on a virtual Android display, 2026-12-02

## Observed

A physical Android phone running Termux native and Anland displayed KDE Plasma on the PC monitor connected through scrcpy over USB. The photograph shows Plasma and a Konsole window after running `kscreen-doctor -o`. KDE reported output `anland-1` as connected and enabled, with active mode `1920x1080@60.00`, geometry `1920x1080` and scale `1`. The reported refresh mode is not a measurement of stream frame rate.

This experiment runs the Linux desktop on the phone. It is a separate CarryOS execution mode from the browser-hosted Unkernel pairing experiment.

## Setup

Keep the Termux session alive. Create the virtual display on the PC and launch Anland on it:

```powershell
scrcpy -d --new-display=1920x1080/160 --start-app=com.anland.termux --no-vd-destroy-content --fullscreen
```

Use the installed Termux-native `anland`, `kwin_wayland` and `startplasma-wayland` on the phone. When relaunching Plasma, check that a previous compositor is not active. The failed attempt could not lock `$TMPDIR/run/wayland-0.lock`. The succeeding attempt gave Plasma a new private `XDG_RUNTIME_DIR` created with `mktemp -d`, kept the existing Anland socket at `$TMPDIR/anland/display_daemon.sock`, and launched `startplasma-wayland` under `dbus-run-session` with the Anland/KGSL environment. No old lock or socket was deleted.

## Open checks

- Keep Plasma visible on the monitor while an unrelated Android application is active on the phone. Verify mouse and keyboard input while both are visible. The photograph shows the monitor only.
- Test handset lock, idle, disconnect/reconnect and a fresh start. Earlier terminal runs ended with signal 9. The available system logs did not establish the cause of the observed interruption.
- Konsole displayed a separate startup error: the installed Node executable expected `libicui18n.so.78`. `kscreen-doctor` ran afterward. Diagnose the Termux package versions before relying on Node-based tooling.

Evidence is a user-supplied photograph and session logs. Device-generated IDs and private configuration are omitted.
