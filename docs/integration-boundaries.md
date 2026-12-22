# Cross-stack integration boundaries

## BDFS — build and namespace authority

BDFS owns OS-family build contracts, RootFS/filesystem hierarchy semantics, tree inspection, artifact integrity, snapshots and recovery primitives. This repository consumes BDFS versioned contracts and emits plans/manifests; it must not duplicate BDFS storage or RootFS execution internals.

The BDFS OS-build API in BDFS PR #288 is still a proposed contract, not a runnable `bdfs-os` service. The builder must therefore treat BDFS Stage3/backend capability as unavailable until a versioned service/adapter and matching evidence are published. BDFS PR #281's Meta Mirror namespace engine is a separate package namespace/exchange subsystem; use its shared manifest and trust concepts where compatible, but do not duplicate its composer or storage service.

## FSA — admission, orchestration and authorization

FSA owns source admission, immutable Git/source identity, workflow scheduling, evidence correlation and authorization. This engine does not call GitHub/GitLab, dispatch workflows, create provider branches or make publication decisions.

A future FSA adapter should consume the builder's deterministic plan and output manifests through a versioned, read-only interface. It must bind the request to immutable source revisions, exact adapter versions, target tuple, plan digest and the applicable FSA #1011 authorization decision. FSA #1458's BDFS routing and #1220's read-only repository classification are research inputs; neither is a general build executor. The current FSA registry/binding proposals (#1250 and #1570) remain draft and stacked on the still-unresolved canonical #1168/#1175 ownership contracts. Engine registration/binding dependencies must be accepted and implemented before claiming FSA-native orchestration. This repository was scaffolded through direct GitHub repository operations; no FSA build workflow was run or represented as having run.

## KPort — package-source and consumer authority

KPort owns package-source metadata, package identity, package transaction policy and KDE Discover consumer behavior. It may supply package-source inputs through registered adapters, but it must not be treated as the owner of RootFS composition or BDFS artifact qualification.

KPort PR #101 defines a fail-closed BDFS namespace metadata bridge; #104 consumes pinned BDFS target profiles; #54/#55 define Debian-family profiles; #68 and #109 provide Alpine and Arch evidence slices. These are distinct source kinds and evidence levels. A KPort adapter cannot promote unverified source metadata to a built, installable or trusted package.

## Execution and activation gates

- All current commands in this repository are offline and plan-only.
- No FSA workflow dispatch, provider API call, source fetch, build, package transaction, BDFS mount, filesystem write, snapshot mutation, signing, publication, OTA installation, deployment or mirror propagation is performed.
- A future executor must be a separate component with isolated workers, least privilege, pinned source/toolchain/recipe identities, resource and network policy, artifact digest verification, provenance, SBOM and target-specific qualification.
- Merge, release, mirror propagation, protected workflow dispatch and production activation remain separately gated under FSA #1011 and the owning repository's controls.
