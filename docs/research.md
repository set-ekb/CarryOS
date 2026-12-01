# Research and upstream references (2026-12-01)

Primary documentation checked; no upstream code imported and no runtime tests performed.

| Source | Relevant capability | Gap for CarryOS |
|---|---|---|
| [Unkernel source](https://github.com/pithings/unkernel) / [live demo](https://unkernel.dev/) | Real Linux kernel compiled to WebAssembly, AArch64 userspace, browser desktop and browser-local persistence; candidate version v0.3.0-261130-3ef745b shown by demo | Replace or adapt local persistence, inspect file/disk APIs and snapshot portability; verify browser requirements and actual applications |
| [WebVM](https://webvm.io/) / [CheerpX overview](https://cheerpx.io/docs/overview) | Browser-side x86 Linux execution | Alternative runtime; licensing and integration constraints require review |
| [CheerpX filesystems](https://cheerpx.io/docs/guides/File-System-support) | HTTP read-only devices, writable IndexedDB overlay, in-memory devices | Browser-local storage is not phone-authoritative persistence |
| [PairDrop technical documentation](https://github.com/PairDrop-nearby/PairDrop/blob/master/docs/technical-documentation.md) | WebRTC, signaling, STUN/TURN, device file transfer | Not a Linux guest file bridge, nor a complete CarryOS authentication or session-lifecycle solution |
| [IBM SoulPad, MobiSys 2005](https://research.ibm.com/publications/reincarnating-pcs-with-portable-soulpads) / [USENIX paper](https://www.usenix.org/conference/mobisys2005/reincarnating-pcs-portable-soulpads) | Portable OS and suspended VM on a portable device, using host resources | Required booting the host rather than a browser tab; historical precedent, not a browser implementation |

## Research backlog
- Inspect Unkernel runtime APIs, worker requirements, network proxy and storage/export semantics; pin revision for a reproducible PoC.
- Compare guest file bridge vs incremental encrypted disk/snapshot transfer. Prefer simple file synchronization for MVP.
- Evaluate WebRTC peer authentication, short-lived signaling, TURN, replay resistance and data integrity. No private data during initial tests.
- Audit upstream licenses at exact revisions. Unkernel repository advertises GPL-2.0 and MIT licenses; determine file-level obligations and distribution model before copying. Do not assume other libraries are license-compatible.
- Investigate browser capability matrix, Android foreground/background constraints, security of cache cleanup, memory and bandwidth limits.
- Keep code provenance and link to official documentation rather than copying upstream text.

Conclusion: the portable-environment concept has historical precedent and modern components exist; no identical complete implementation was identified in this limited search. Novelty and production viability are not established.
