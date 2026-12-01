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
