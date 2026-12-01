# Architecture (draft 0.1)

## Requirements
Phone is the authoritative store and session authorization device. Host browser supplies CPU/RAM and UI; no native host installation in the target scenario. Local network first, internet later. No phone link means no continuing session. Restore saved files/settings; application snapshots are optional research. Host peripherals are not required for MVP.

## Proposed components
- Android companion: app-private workspace, explicit pairing approval, scoped file operations, session heartbeat, revision and atomic write acknowledgements. Start with a synthetic-data prototype; native Android lifecycle/foreground service behavior must be tested.
- Browser shell: HTTPS, QR challenge bound to session and peer identity, runtime loader, session supervisor, file bridge. Never put permanent credentials into QR codes.
- Linux guest: immutable base image + temporary writable layer; explicit bridge for selected workspace files. Candidate Unkernel; evaluate its APIs before committing to a fork. WebVM is an alternative.
- Signaling/relay: minimal metadata and short-lived sessions; WebRTC data channel candidate, STUN/TURN when needed. Authentication and encryption must be tested; do not equate QR or WebRTC alone with authenticated pairing.
- Persistence: versioned manifest, per-file content hash (candidate SHA-256 for integrity, not authentication), atomic phone-side writes, conflict detection, optional encrypted snapshots later. Avoid persistent browser storage by design; upstream defaults must be inspected.

## Session lifecycle
UNPAIRED -> PAIRING -> AUTHORIZED -> ACTIVE -> LOCKED (link loss) -> ACTIVE (authenticated reconnect) or TERMINATED (timeout or explicit logout). Heartbeat and bounded reconnect duration are parameters, not established values. Termination stops guest and channels, revokes session authorization, discards transient storage; only acknowledged writes are guaranteed to have reached phone. Never claim secure erasure of browser/OS caches or memory on an untrusted host.

## MVP acceptance
1. Boot Linux in desktop Chromium with synthetic files; record runtime revision, browser, time, memory, limitations.
2. Pair a phone using a fresh single-use challenge. Reject expired/replayed challenges and wrong peers.
3. Import test.txt, edit it in guest, write back and verify hash on phone. Test conflicting edit, interrupted transfer and retry without corruption.
4. Disconnect phone: lock immediately on detection; terminate after bounded timeout. Verify no further authorized operations; check browser stores and document residual risks.
5. Open a second browser, re-pair, recover acknowledged content and profile. No data silently carried over from previous host.
6. Only after the above, evaluate internet NAT traversal, GUI app availability, TV browser compatibility and session snapshots.

## Open questions
Runtime API for external file/disk bridge; startup size and speed; browser cross-origin isolation/worker support; Android background and battery limits; bandwidth; license inventory; threat model for untrusted host; multiple concurrent sessions. Full application restoration and arbitrary native binaries are not promised.

No implementation or tests have been run. This is a design proposal.
