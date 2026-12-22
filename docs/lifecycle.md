# Lifecycle and contracts

## Canonical lifecycle

1. **Resolve** sources, distro releases, architectures, package sets, overlays, and pinned revisions.
2. **Plan Stage3** and validate dependency compatibility and reproducibility inputs.
3. **Build Stage3** in a future isolated executor; verify digest, provenance, and SBOM.
4. **Plan Prefix** and validate path ownership, collision rules, and namespace boundaries.
5. **Assemble Prefix** in a future isolated staging area; never mutate the host root.
6. **Snapshot and attest** the verified blend before making it eligible for recovery or OTA.
7. **Plan Recovery** against a specific verified snapshot and target state.
8. **Plan OTA** against an explicit source/target version pair and compatibility matrix.
9. **Promote** only after independent validation, signature verification, and explicit release authorization.

## Shared manifest invariants

- Every manifest has a schema version and stable blend identifier.
- Every source is pinned to an immutable revision or digest; floating references are not release inputs.
- Architecture and distro release are explicit.
- Artifact references include content digests; filenames alone are not identity.
- Provenance records the builder identity, toolchain, source revisions, and timestamps.
- Stage outputs are immutable after verification; changes create a new blend revision.
- Recovery and OTA plans name both the current and target revisions.
- Unknown schema versions, missing digests, incompatible architectures, and unresolved source references fail closed.

## Integration seams

- Distro-build adapter: translates upstream build-engine inputs/outputs to Stage3 contracts.
- BDFS artifact adapter: resolves content-addressed artifacts and snapshot metadata.
- Prefix adapter: validates layout without mounting or writing during planning.
- Recovery adapter: reads snapshot/provenance metadata and emits rollback plans.
- OTA adapter: assembles update metadata and compatibility checks; signing and publication are separate services.

Adapters must be independently testable and must not embed credentials or bypass policy checks.
