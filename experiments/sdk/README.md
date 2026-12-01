# CarryOS SDK file probe

Tested 2026-12-01 with Node 24.22.3 and headless Chromium 158.0.8127.0. Both booted the bundled base Linux system and passed. No Debian image or persistent data disk is needed. The fixture text matches the earlier Debian baseline for byte comparison.

From this directory:

```sh
npm install --no-save --ignore-scripts unkernel@0.3.0-261130-3ef745b
node guest-roundtrip.mjs
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/browser-probe.html in a JSPI-capable browser. The page creates a MemoryFs containing test.txt, mounts it at /work, boots the Wasm kernel and invokes a guest shell through vm.exec. It checks the original content from guest stdout, reads the modified file through the SDK, hashes the bytes and stops the VM.

Observed browser output:

```text
PASS 44 bytes 2bdea15341281300e4d47db48e360856126f46e73ac16198f9a44deddee1ed6e
```

The browser supplies the fixture. Pairing, physical Android storage, disconnect handling and phone-side write acknowledgement remain open.
