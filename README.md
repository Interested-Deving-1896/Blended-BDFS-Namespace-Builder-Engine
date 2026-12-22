# Blended-BDFS-Namespace-Builder-Engine

A BDFS engine for composing, validating, recovering, and updating a blended BDFS namespace across distro and filesystem inputs.

**Foundation:** [Linux-Distro-Build-Engine](https://github.com/Interested-Deving-1896/Linux-Distro-Build-Engine)  
**BDFS integration target:** [btrfs-dwarfs-framework](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework)

## Capability lanes

| Capability | Responsibility | Initial safety boundary |
|---|---|---|
| **BDFS-Blend-Stage3** | Resolve source distro stages, profiles, packages, overlays, architecture and build provenance into a reproducible blended Stage3 plan. | Plan and validate only; no privileged build execution yet. |
| **BDFS-Blend-Prefix** | Assemble a relocatable, namespace-aware prefix from validated Stage3 inputs; define mount, ownership, path and environment contracts. | Describe and validate prefix layout; no host writes or mounts. |
| **BDFS-Blend-Recovery** | Inspect manifests, snapshots and provenance; produce recovery/rollback plans for a known-good blend. | Read-only inspection and plan output; no destructive rollback. |
| **BDFS-Blend-OTA** | Build signed, versioned update bundles with compatibility checks, staged rollout metadata and rollback linkage. | Bundle metadata planning only; no signing-key access, publication or installation. |

## Current status

This repository is an architecture, contract and offline-planning implementation. The upstream distro-build repository is currently a minimal README-only foundation, so this project does not claim to inherit a working distro build pipeline. All BDFS input adapters are admitted through a versioned, provider-neutral registry; provider-specific payloads remain opaque, and contract-only/planned/unverified adapters are not promoted to executable support. The research catalogue records the BDFS/FSA/KPort adapter candidates found so far.

## Quick start

Requires Python 3.10+.

```sh
python -m bdfs_blend.cli validate config/blend.example.json
python -m bdfs_blend.cli plan config/blend.example.json
python -m bdfs_blend.cli resolve-layers config/layers.example.json
python -m unittest discover -s tests -v
```

The CLI is intentionally non-privileged and plan-only. `validate-source` checks a provider-neutral source envelope against the adapter catalogue; the current research catalogue deliberately blocks adapters that are only contract-level, planned or unverified. `resolve-layers` emits a deterministic conflict report and never writes a tree. It does not mount filesystems, modify host paths, build images, invoke package managers, sign artifacts, publish OTA payloads, or install updates.

## Layout

- `config/`: example blend inputs and policy.
- `docs/`: architecture, lifecycle and safety contracts.
- `schemas/`: machine-readable manifest contract.
- `src/bdfs_blend/`: plan-only CLI and validation.
- `tests/`: offline unit tests.

See [Architecture](docs/architecture.md), [Input adapters](docs/input-adapters.md), [Layering and conflict resolution](docs/layering-and-conflicts.md), [Cross-repository PR research](docs/research-audit.md), [Integration boundaries](docs/integration-boundaries.md), [Lifecycle](docs/lifecycle.md), and [Safety](docs/safety.md).
