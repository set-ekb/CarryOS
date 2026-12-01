# CarryOS pairing and save probe

Two browser roles use a trusted Node relay. The desktop boots the bundled Unkernel base in WebAssembly, mounts one synthetic file in MemoryFs, edits it with vm.exec and checks the receipt. The phone role stores text in localStorage of the same browser profile and origin. The relay can read all messages. Use synthetic data only. This probe requires a running relay; it does not install software in either client browser.

## Reproduce on one machine

Use Node 24, from this directory:

```sh
npm install --ignore-scripts
npm start
```

Open http://127.0.0.1:8123 in Chromium. Open its invitation in a separate browser profile and approve. Each invitation is consumed on first approval or expires after two minutes. The desktop runs a fixed edit. The phone reads back the saved text and returns its SHA-256.

Optional automated test with Python Playwright and Chromium installed: run `python smoke.py` while the loopback server is running. Set CHROMIUM_BIN to use an installed browser executable.

## Physical Android / LAN

Run the relay on a machine reachable by both devices. Supply a TLS certificate for its DNS name trusted by both devices. Use the same origin on subsequent visits to access saved test data. Replace the example hostname and certificate paths:

```sh
PUBLIC_ORIGIN=https://carryos.example:8123 TLS_CERT=/path/to/fullchain.pem TLS_KEY=/path/to/key.pem npm start
```

Open that origin on the desktop, scan its QR on the phone, confirm the exchange, check the receipt on the desktop, then reload the phone page and verify the saved text. Never publish the live invitation or certificates' private keys.

## Evidence and limits, 2026-12-01

Headless Chromium 158.0.8127.0, two isolated contexts plus a third for replay. Approved transfer, real guest edit, desktop receipt check, page reload on the phone role and rejection of the used invitation all passed. First save: 43 UTF-8 bytes, SHA-256 daa60c4493d5151f5ad3dfa4c224a0d678550ae9be1b2c2bdc202e1345524f0e. The test followed the link encoded in the QR. Physical camera scanning, TLS on a real LAN, Android lifecycle, heartbeat timeout on a silent network partition and multi-device recovery are pending. A browser profile reset removes localStorage. Concurrent editing across tabs, durable native file commits, and authenticated reconnection are outside this probe.

## HTTPS and disconnect checks, checkpoint 1.3

A separate local HTTPS test decoded the actual rendered QR pixels and opened that URL. Chromium trusted the ephemeral test certificate by its public-key pin; the simulated phone used the supplied test CA certificate. All three scenarios passed: normal save with reload and digest check, explicit phone close before acknowledgement, and an open TCP socket with no WebSocket pong or acknowledgement. Both failure cases received the guest edit before disconnect, produced no desktop receipt and ended with the guest exit promise settled. The relay pings every 5 seconds and terminates an unresponsive socket at the next tick. This covers an unreachable phone while the desktop can still reach the relay. It does not establish a wall-clock deadline for a suspended browser or a disconnected desktop.

To repeat, start the HTTPS relay as above using a short-lived test certificate. With the same PUBLIC_ORIGIN and TLS_CERT in the test shell, install Python Playwright, Pillow and zxing-cpp, and a compatible Chromium executable. Run from this directory:

```sh
export TEST_SPKI="$(openssl x509 -in "$TLS_CERT" -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | openssl base64 -A)"
python disconnect-test.py
```

Physical Android trust, camera focus and background behavior remain untested. The current disconnect policy ends the guest immediately on detected loss; reconnect requires a new invitation.

## Desktop loss and a new desktop, checkpoint 1.4

An active desktop probes the relay every three seconds. Only the matching reply renews its 12-second lease. On expiry the page closes the session and stops the guest locally. The test suppressed all return-path application frames after the desktop sent its edit, leaving TLS connected and the phone responsive. It checked local timeout, guest exit and absence of a receipt. Server pings still cover a silent phone. Timer scheduling depends on the browser; a frozen page cannot guarantee real-time termination.

The same mobile browser also scanned a fresh invitation from a second, isolated desktop context. The second guest received the last confirmed 43-byte file and returned 63 bytes after its own edit. Both receipts matched independent hashes on reload. Reopening a new QR in an existing phone tab previously reused the old session because the URL changed only in its fragment. The mobile page now starts a fresh session for that navigation. This tests file continuity, not VM snapshot migration.
