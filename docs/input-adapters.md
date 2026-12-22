# Provider-neutral input adapter architecture

## Normative rule

The builder accepts **all BDFS Input adapters through one versioned adapter protocol**. The common engine does not maintain a hard-coded distribution allowlist, package-manager switch statement, or provider-specific field model. Adapter identity, version, input kinds, capabilities, support state and evidence are registered explicitly. New adapters can be added without changing the blend manifest or the four lifecycle engines.

This is an extensible contract, not a claim that every discovered adapter is already implemented. The research catalogue in `config/adapter-catalog.research.json` records candidates found in BDFS, FSA and KPort open PRs. Its entries are non-activating evidence records. Contract-only, planned, unverified and unavailable adapters may be represented and inspected, but cannot be used to claim an executable build.

## Adapter boundary

An adapter is responsible for translating one authoritative provider/source format into a provider-neutral source-input envelope. It may parse metadata and validate provider-specific identity, but it must not let provider-specific semantics leak into the shared namespace model.

The common envelope carries:
- adapter ID and adapter version;
- provider identity, locator and immutable revision;
- optional SHA-256 content digest;
- generic content kind and format;
- target family, distribution/release where relevant, architecture and ABI;
- explicit layer role, precedence and merge policy;
- trust and license evidence state;
- opaque adapter-owned payload for data that must remain provider-specific.

The common engine never executes adapter payloads, package hooks, pacscripts, PKGBUILDs, build scripts, shell fragments or arbitrary command arrays. Adapter execution is a separate capability and is not enabled by this plan-only implementation.

## Coverage discovered during PR research

The current audit surfaced these adapter families and contracts:

| Source area | Discovered inputs | Research evidence | Current interpretation |
|---|---|---|---|
| BDFS OS build | Linux distribution, Android/AOSP, Gentoo, ChromiumOS | BDFS #288 | Shared family envelope; backend maturity differs by family. |
| BDFS package-manager inventory | APT, APK, DNF, Nix, pacman, Portage, XBPS, Zypper | BDFS repository source map for `lkm/` | Existing provider inventory, not proof that each is a RootFS builder. |
| KPort Debian family | Debian, Devuan, Ubuntu, KDE Neon overlay; APT kept distinct from Pacstall | KPort #54/#55 | Read-only profile contract and trust policy. |
| KPort Alpine | APKINDEX | KPort #68 | Metadata parser only; signature and package trust remain unverified. |
| KPort Arch | VAUR snapshot | KPort #109 | Offline evidence adapter; not package execution or installation. |
| BDFS namespace exchange | BDFS namespace envelope | KPort #101 | Quarantined export and fail-closed consumer bridge. |
| BDFS target profiles | Userspace target profile and artifact manifest | BDFS #256; KPort #104 | Exact-revision schema consumption; profile does not imply a built artifact. |

This is a research inventory, not an exhaustive or authoritative enumeration of every BDFS adapter. The registry protocol is intentionally open-ended so further BDFS inputs can be registered without changing the common model.

## Lifecycle integration

- **BDFS-Blend-Stage3** consumes validated source inputs and emits a deterministic build plan and provenance requirements.
- **BDFS-Blend-Prefix** consumes verified Stage3 outputs and generic layer descriptors; it does not assume Gentoo Prefix or any one package database.
- **BDFS-Blend-Recovery** consumes immutable manifests, artifact digests and snapshot evidence; storage-specific recovery remains delegated to the owning BDFS adapter.
- **BDFS-Blend-OTA** consumes verified source/target manifests and compatibility evidence; signing, publication and installation remain separate gated operations.

An adapter may advertise only the capabilities for which it has evidence. A package-index parser cannot claim package resolution, a profile validator cannot claim a built RootFS, and a compile matrix cannot claim a bootable image.

## Failure behavior

Unknown adapter IDs, unsupported protocol versions, mutable/unpinned identities, revoked or unverified trust, missing evidence, unsupported target tuples and adapter-version mismatches fail closed. There is no automatic fallback to another distro, package manager, architecture alias, mirror, or adapter.

## Compatibility

The canonical model is independent of distro names, package formats, init systems, libc, filesystem formats and source-control providers. Those details remain in the adapter payload and evidence. Canonical target identifiers are preserved exactly; alias normalization is adapter-owned and must be evidence-backed for the specific operation.
