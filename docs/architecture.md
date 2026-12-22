# Architecture

## Purpose

The Blended BDFS Namespace Builder Engine composes multiple compatible distro and filesystem inputs into one versioned BDFS namespace. It is a BDFS-side orchestration and contract layer, not a replacement for distro-specific build systems.

## Foundation relationship

`Linux-Distro-Build-Engine` is the designated foundation and upstream integration point. Its current repository contains only a README, so the integration is presently a declared dependency boundary rather than a code-level adapter. When that repository gains executable build contracts, adapters must pin a version/commit and map its outputs into the Stage3 input contract.

BDFS remains the target namespace/runtime integration. This engine should consume and produce documented artifacts rather than fork BDFS internals or duplicate BDFS storage/runtime responsibilities.

## Capability architecture

### BDFS-Blend-Stage3

Inputs: distro identity, architecture, release, source-stage references, package/profile selections, overlays, repositories, and reproducibility metadata.

Outputs: an immutable Stage3 artifact reference, provenance/SBOM references, content digests, and a blend manifest. The first implementation is a planner/validator. Build execution requires an isolated builder, pinned inputs, resource limits, and artifact verification.

### BDFS-Blend-Prefix

Consumes a validated Stage3 artifact and maps it into a prefix layout. The contract must describe namespace root, merged paths, package database boundaries, configuration ownership, mount expectations, and collision policy. A prefix plan must never write into the host root by default.

### BDFS-Blend-Recovery

Consumes a blend manifest, artifact digests, snapshot references, and recovery policy. It determines the last verified state and emits a recovery plan. Recovery must be transaction-aware, preserve evidence, and refuse ambiguous or incomplete rollback targets.

### BDFS-Blend-OTA

Consumes a verified release and compatibility metadata. It produces a versioned update manifest and payload plan with source/target versions, architecture, channel, required migrations, integrity metadata, and rollback reference. Signing, publication, rollout, and installation are separate privileged stages and remain disabled until explicitly implemented and authorized.

## Shared data flow

```text
Distro inputs
    |
    v
BDFS-Blend-Stage3 ---> immutable Stage3 + provenance
    |
    v
BDFS-Blend-Prefix ---> namespace/prefix layout
    |
    +----> BDFS-Blend-Recovery ---> verified restore plan
    |
    +----> BDFS-Blend-OTA -------> update bundle plan
```

All stages exchange versioned JSON manifests and content-addressed artifact references. A stage may consume only outputs that passed schema, digest, provenance, and policy validation.


## Provider-neutral input and layering contracts

All source systems enter through the versioned input envelope and adapter descriptor in `schemas/source-input.schema.json` and `schemas/adapter-descriptor.schema.json`. The common core retains provider identity, immutable revision, content digest, target tuple, trust evidence and explicit layer metadata. Provider-specific fields remain opaque in `adapter_payload`; no distro or package manager is privileged by the core.

The current registry is a research inventory, not a support declaration. Adapter capability and maturity are separate fields. Unknown, contract-only, planned, unverified, or unavailable adapters are blocked from executable claims. See [input adapter architecture](input-adapters.md) and the [research audit](research-audit.md).

Layer order is explicit and deterministic. Identical content can be coalesced while retaining provenance; different content, object-type, metadata, structural, or semantic conflicts block by default. A path-specific higher-precedence override requires an explicit resolution record and cannot override structural or semantic incompatibility. See [layering and conflict resolution](layering-and-conflicts.md).
