# Cross-repository open-PR research audit

**Scope:** targeted open-PR research in BDFS, FSA and KPort for the Blended BDFS Namespace Builder Engine. This is not a full review of every open PR in those repositories, and no PR is treated as merged or approved merely because it is listed here.

## BDFS

- [#288 — standalone Linux Distro Build Engine architecture](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/288): proposes a provider-neutral OS-build request/result contract and family adapters. It explicitly distinguishes contract from a runnable service. Linux distribution, Android/AOSP, Gentoo and ChromiumOS have separate source/target requirements; planned does not mean supported.
- [#281 — Meta Mirror BDFS Blended Namespace](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/281): contains shared package/metapackage schemas, deterministic composition and offline validation, with FSA and KPort boundaries. It is a related namespace exchange/composition subsystem, not a replacement for this OS lifecycle builder.
- [#256 — userspace target profiles](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/256): target profiles and artifact manifests bind exact profile identity and provenance. A profile or not-produced manifest is not an artifact.
- [#112 — distro conversion plan](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/112): plan-only source/target distro metadata and safety invariants; no converter or executor is implied.
- [#166 — FHE/DTE contracts](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework/pull/166): read-only tree inventory and separate filesystem hierarchy profiles. Debian 12 amd64 is a fixture, not proof of broad RootFS support.
- BDFS `profiles/filesystem/repository-source-map.md` identifies package-manager providers in `lkm/` (APT, APK, DNF, Nix, pacman, Portage, XBPS and Zypper). This is an inventory lead, not evidence that these are all OS-build adapters.

## FSA

- [#1458 — Agnostic Git Repo to BDFS Blended Namespace](https://github.com/Interested-Deving-1896/fork-sync-all/pull/1458): provider-neutral immutable Git identity and routing plans; explicitly offline and pending canonical registry wiring.
- [#1220 — repository classification and package planning](https://github.com/Interested-Deving-1896/fork-sync-all/pull/1220): read-only classification, immutable commit input and no duplicated BDFS package semantics.
- [#1381 — OS-agnostic AIE provider contract](https://github.com/Interested-Deving-1896/fork-sync-all/pull/1381): FSA admission/orchestration remains separate from BDFS environment/build ownership; no unsupported environment should be dispatched.
- [#1487 — bidirectional base-overlay planner](https://github.com/Interested-Deving-1896/fork-sync-all/pull/1487): deterministic overlay planning and path-overlap conflict detection; useful conflict-policy research, not a substitute for RootFS object semantics.

## KPort

- [#54 — Debian-family consumer contract](https://github.com/Interested-Deving-1896/KPort/pull/54) and [#55 — profile schema/validator](https://github.com/Interested-Deving-1896/KPort/pull/55): keep Debian, Devuan and Ubuntu distinct; KDE Neon is an explicit Ubuntu-based overlay; APT trust and Pacstall routing remain separate.
- [#68 — Alpine APKINDEX inspection](https://github.com/Interested-Deving-1896/KPort/pull/68): read-only parser; signature, repository trust, binary archive validation and installation are not included.
- [#109 — Arch/VAUR evidence adapter](https://github.com/Interested-Deving-1896/KPort/pull/109): offline source evidence; does not execute PKGBUILDs or install packages.
- [#101 — BDFS namespace metadata bridge](https://github.com/Interested-Deving-1896/KPort/pull/101): quarantined export and fail-closed BDFS consumer bridge; local exchange is not a network service.
- [#104 — BDFS userspace target-profile consumer](https://github.com/Interested-Deving-1896/KPort/pull/104): exact-revision schema consumption; metadata-only or not-produced profiles/artifacts remain blocked.

## Architectural decisions carried forward

1. Use a versioned provider-neutral source-input envelope and adapter registry.
2. Keep provider-specific payloads opaque to the common core.
3. Record adapter support/evidence independently from adapter identity.
4. Reuse BDFS-owned build, filesystem, artifact and recovery semantics; FSA remains orchestration/admission and KPort remains package-source/transaction authority.
5. Require explicit deterministic layer precedence and fail-closed conflict handling.
6. Do not duplicate the Meta Mirror namespace engine or turn a package-index adapter into a RootFS builder.
