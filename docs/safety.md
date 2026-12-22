# Safety and execution boundaries

## Current implementation

The current CLI is a local, offline validator and planner. It has no privileged execution path and makes no network calls.

## Explicitly out of scope until separately implemented and authorized

- Mounting, formatting, partitioning, or modifying block devices.
- Writing to host prefixes, system directories, boot partitions, or live namespaces.
- Running package managers or arbitrary hooks from input manifests.
- Executing untrusted distro build scripts outside a sandbox.
- Deleting snapshots or performing rollback/recovery writes.
- Accessing signing keys, generating signatures, publishing releases, or deploying OTA updates.
- Installing OTA payloads or changing production update channels.

## Required controls before execution

- Isolated, ephemeral build workers with no ambient host privileges.
- Pinned and verified source inputs; allowlisted repositories and artifact origins.
- Strict path canonicalization and traversal prevention.
- Resource/time/network limits and explicit build-step allowlists.
- Content digests, provenance, SBOM, and reproducibility checks.
- Atomic staging and promotion with rollback checkpoints.
- Signed update metadata and verified signatures before installation.
- Human approval for destructive, privileged, production, release, and rollout operations.
- Read-only PR validation for untrusted contributions; no secrets exposed to fork code.

## Fail-closed behavior

Missing or ambiguous inputs, unsupported schema versions, digest mismatches, architecture conflicts, untrusted hooks, and unknown execution modes must stop the plan. A plan is not authorization to execute.
