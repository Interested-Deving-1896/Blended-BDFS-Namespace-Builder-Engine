"""Provider-neutral, fail-closed input adapter registry.

This module validates adapter metadata and source envelopes only. It never
loads or executes adapter code, package recipes, hooks, or provider commands.
"""
from __future__ import annotations

import re
from typing import Any

SUPPORT_STATES = {"implemented", "contract-only", "planned", "unverified", "unavailable"}
TRUST_STATES = {"verified", "unverified", "quarantined", "revoked"}
DIGEST_RE = re.compile(r"^sha256:[0-9a-fA-F]{64}$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,127}$")
MUTABLE_REVISIONS = {"main", "master", "latest", "head", "stable", "testing", "rolling", "develop", "development"}


class AdapterError(ValueError):
    """Raised when an adapter or source input cannot be safely accepted."""


def validate_adapter_descriptor(descriptor: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(descriptor, dict):
        return ["adapter descriptor must be an object"]
    required = {"schema_version", "adapter_id", "adapter_version", "domain", "input_kinds", "capabilities", "support_state", "execution"}
    missing = sorted(required - descriptor.keys())
    if missing:
        return ["missing adapter descriptor fields: " + ", ".join(missing)]
    if descriptor.get("schema_version") != "1.0":
        errors.append("unsupported adapter descriptor schema_version")
    if not isinstance(descriptor.get("adapter_id"), str) or not ID_RE.fullmatch(descriptor["adapter_id"]):
        errors.append("adapter_id must be a portable lowercase identifier")
    for field in ("adapter_version", "domain"):
        if not isinstance(descriptor.get(field), str) or not descriptor[field].strip():
            errors.append(f"{field} must be a non-empty string")
    for field in ("input_kinds", "capabilities"):
        value = descriptor.get(field)
        if not isinstance(value, list) or (field == "input_kinds" and not value):
            errors.append(f"{field} must be an array" + (" with at least one item" if field == "input_kinds" else ""))
        elif any(not isinstance(item, str) or not item.strip() for item in value):
            errors.append(f"{field} entries must be non-empty strings")
        elif len(set(value)) != len(value):
            errors.append(f"{field} must not contain duplicates")
    if descriptor.get("support_state") not in SUPPORT_STATES:
        errors.append("support_state is unsupported")
    execution = descriptor.get("execution")
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
    else:
        if execution.get("network") not in {"none", "read-only", "allowlisted", "unrestricted"}:
            errors.append("execution.network is unsupported")
        if execution.get("host_mutation") is not False:
            errors.append("host_mutation must be false in the plan-only adapter registry")
        if execution.get("privileged") is not False:
            errors.append("privileged must be false in the plan-only adapter registry")
    return errors


def validate_source_input(source: object, registry: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if not isinstance(source, dict):
        return ["source input must be an object"]
    required = {"schema_version", "source_id", "adapter", "identity", "content", "target", "trust"}
    missing = sorted(required - source.keys())
    if missing:
        return ["missing source input fields: " + ", ".join(missing)]
    if source.get("schema_version") != "1.0":
        errors.append("unsupported source input schema_version")
    source_id = source.get("source_id")
    if not isinstance(source_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", source_id):
        errors.append("source_id must be a portable identifier")
    adapter = source.get("adapter")
    if not isinstance(adapter, dict):
        errors.append("adapter must be an object")
        adapter_id = None
    else:
        adapter_id = adapter.get("id")
        if not isinstance(adapter_id, str) or not ID_RE.fullmatch(adapter_id):
            errors.append("adapter.id must be a portable lowercase identifier")
        if not isinstance(adapter.get("version"), str) or not adapter["version"].strip():
            errors.append("adapter.version must be non-empty")
    descriptor = registry.get(adapter_id) if adapter_id else None
    if descriptor is None:
        errors.append("unknown adapter; registration is required")
    else:
        errors.extend(validate_adapter_descriptor(descriptor))
        if descriptor.get("support_state") != "implemented":
            errors.append("adapter is not implemented; planning/execution claim is blocked")
        if isinstance(adapter, dict) and adapter.get("version") != descriptor.get("adapter_version"):
            errors.append("adapter version does not match registered descriptor")
        content = source.get("content")
        if isinstance(content, dict) and content.get("kind") not in descriptor.get("input_kinds", []):
            errors.append("content.kind is not declared by this adapter")
    identity = source.get("identity")
    if not isinstance(identity, dict):
        errors.append("identity must be an object")
    else:
        for field in ("provider", "locator", "revision"):
            if not isinstance(identity.get(field), str) or not identity[field].strip():
                errors.append(f"identity.{field} must be non-empty")
        revision = identity.get("revision")
        if isinstance(revision, str) and revision.strip().lower() in MUTABLE_REVISIONS:
            errors.append("identity.revision must not be a mutable branch, channel, or floating alias")
        if identity.get("immutable") is not True:
            errors.append("identity.immutable must be true and backed by provider evidence")
        digest = identity.get("digest")
        if digest is not None and (not isinstance(digest, str) or not DIGEST_RE.fullmatch(digest)):
            errors.append("identity.digest must be sha256:<64 hex characters>")
    content = source.get("content")
    if not isinstance(content, dict):
        errors.append("content must be an object")
    else:
        for field in ("kind", "format"):
            if not isinstance(content.get(field), str) or not content[field].strip():
                errors.append(f"content.{field} must be non-empty")
    target = source.get("target")
    if not isinstance(target, dict):
        errors.append("target must be an object")
    else:
        for field in ("family", "architecture"):
            if not isinstance(target.get(field), str) or not target[field].strip():
                errors.append(f"target.{field} must be non-empty")
    trust = source.get("trust")
    if not isinstance(trust, dict):
        errors.append("trust must be an object")
    elif trust.get("state") not in TRUST_STATES:
        errors.append("trust.state is unsupported")
    elif trust.get("state") != "verified":
        errors.append("source trust is not verified")
    return errors


def normalize_source_input(source: dict[str, Any], registry: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Return a generic layer record; provider-specific payload remains opaque."""
    errors = validate_source_input(source, registry)
    if errors:
        raise AdapterError("; ".join(errors))
    layer = source.get("layer", {})
    if not isinstance(layer, dict):
        raise AdapterError("layer must be an object")
    precedence = layer.get("precedence", 0)
    if not isinstance(precedence, int) or isinstance(precedence, bool):
        raise AdapterError("layer.precedence must be an integer")
    return {
        "source_id": source["source_id"],
        "adapter_id": source["adapter"]["id"],
        "adapter_version": source["adapter"]["version"],
        "provider": source["identity"]["provider"],
        "revision": source["identity"]["revision"],
        "digest": source["identity"].get("digest"),
        "content_kind": source["content"]["kind"],
        "content_format": source["content"]["format"],
        "target": dict(source["target"]),
        "role": layer.get("role", "unspecified"),
        "precedence": precedence,
        "merge_policy": layer.get("merge_policy", "fail-on-conflict"),
        "adapter_payload": source.get("adapter_payload", {}),
    }
