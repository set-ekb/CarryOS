# CarryOS

**Carry your workspace, not your computer.**

CarryOS is an experimental portable personal computing environment. A smartphone holds the user's files, profile and workspace state; a compatible browser on another device runs a Linux environment using that device's CPU and memory. Pair the devices, work with your own desktop, and take the results with you.

## What makes it different

- Client-side Linux execution, not merely screen mirroring or a remote desktop session.
- QR-based pairing with explicit authorization on the phone.
- Phone-authoritative files and settings; transfer only what the session needs.
- Local-network and internet connectivity, with the latter planned after local validation.
- Session termination on loss of phone connectivity; lock immediately, allow a bounded reconnection window, then discard transient state.
- Restore settings and documents first; full application/window or VM-state restoration is a later research goal.

## Status

Research / pre-prototype. No working CarryOS implementation, security guarantee, benchmark or release yet. Browser compatibility and upstream licensing must be validated.

## Initial proof of concept

1. Run a candidate Linux runtime in a supported desktop browser (Unkernel first, WebVM as a comparison).
2. Pair a phone and browser using a one-time challenge with explicit user confirmation.
3. Transfer a synthetic text file, edit it inside the Linux guest and save it back to the phone.
4. Test disconnect, reconnect, termination and temporary-storage handling.
5. Repeat from a second browser and recover the saved file and settings.

The target initial application set is a file manager, editor, office tools, terminal, browser and remote-access client. Availability and performance are not yet established.

## Security boundary

A browser sandbox does not make an untrusted host computer trustworthy. The host may capture input, display or memory. Do not use real private data on an untrusted host. Do not commit credentials, personal files, private configuration or live device identifiers. See [architecture](docs/architecture.md) and [research](docs/research.md).

## Documentation

- [Architecture and MVP acceptance criteria](docs/architecture.md)
- [Research and upstream references](docs/research.md)

## License

Project license not selected yet. Public visibility alone does not grant an open-source license. No upstream code has been imported; review component-specific licenses before reuse.
