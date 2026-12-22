# Layering, precedence and conflict resolution

## Design principle

A blended namespace is a composition of independently identified inputs, not a conversion of every source into one distribution's package model. The engine preserves source identity, ABI, ownership, package database and provenance boundaries while constructing a common namespace plan.

## Layer ordering

Every layer must declare:
- a stable source ID;
- a semantic role (for example base, runtime, desktop, application, hardware, policy or recovery);
- an explicit integer precedence;
- its target tuple and ABI constraints;
- an immutable source revision and digest where bytes are available;
- a declared merge policy.

The plan order is deterministic: ascending precedence, then stable source ID. There is no implicit distro preference, filename-based priority, adapter registration order, or last-writer-wins behavior. A source with a higher precedence is not automatically trusted or compatible.

## Conflict classes

1. **Identical content:** same canonical path, object type and content digest. It may be coalesced while retaining every contributing source and provenance record.
2. **Metadata disagreement:** same path/content but incompatible mode, ownership, xattrs, capabilities, ACLs or security labels. Block until an explicit metadata policy is supplied.
3. **Content collision:** same path with different content digests. Block by default.
4. **Type collision:** file/directory/symlink or other object-type disagreement. Block by default.
5. **Structural collision:** parent/child path overlap, symlink escape, mount-boundary crossing or unsafe path. Always block; it cannot be resolved by precedence.
6. **Semantic collision:** incompatible ABI, libc, init/service model, package database, kernel/userspace contract or target architecture. Block unless the relevant adapter supplies a validated compatibility relation.

## Explicit resolution

A content or metadata collision may be resolved only by a versioned, path-specific resolution record that identifies:
- the exact canonical path;
- the winning source ID and all displaced source IDs;
- a non-empty rationale and policy reference;
- the exact input revisions/digests covered by the decision;
- the reviewer/approval evidence required by the consuming policy.

The selected source must have strictly greater declared precedence than every displaced source. Equal-precedence conflicts cannot be resolved by this mechanism. A resolution is invalidated when any covered source revision, digest, target tuple or adapter version changes.

Structural and semantic collisions cannot be overridden by path precedence. They require correction of the inputs or a separately validated adapter-level compatibility contract.

## Defaults

- Default policy: `fail-on-conflict`.
- Optional safe coalescing: `identical-content-only`.
- `explicit-resolution` is opt-in and requires a complete resolution record.
- No implicit whiteouts, deletions, package replacement, path masking or source promotion.
- Package databases remain separate metadata domains unless an explicit adapter contract proves a safe unified representation.
- The common planner does not install, unpack, mount, chroot, execute hooks or write a target root.

## Current implementation boundary

The offline planner currently enforces relative-path safety, relative symlink containment, identical-content coalescing, content/type collision blocking, explicit higher-precedence path overrides, and file/parent structural collision blocking. Metadata/ownership/ACL/xattr reconciliation and cross-layer ABI/libc/init/package-database compatibility checks remain required adapter-level qualification work; they are not claimed as implemented by the current path planner. Until those checks exist, inputs with unresolved metadata or semantic compatibility must remain blocked by their adapter/qualification state.

## Recovery and OTA consequences

Recovery records the exact ordered layer set and every explicit resolution so rollback can reconstruct the prior namespace deterministically. OTA compatibility compares source, target, layer-set and resolution digests; any changed collision decision requires a new plan and qualification. Update bundles cannot silently rebase onto a different layer graph.
