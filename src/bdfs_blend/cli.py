"""Offline, plan-only CLI for the BDFS blended namespace engine."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from bdfs_blend.adapters import AdapterError, normalize_source_input, validate_source_input
from bdfs_blend.layers import LayerError, resolve_layer_conflicts

CAPABILITIES = {
    "BDFS-Blend-Stage3",
    "BDFS-Blend-Prefix",
    "BDFS-Blend-Recovery",
    "BDFS-Blend-OTA",
}
ARCHITECTURES = {"amd64", "i386", "arm64", "riscv64"}
FOUNDATION = "Interested-Deving-1896/Linux-Distro-Build-Engine"
BDFS_REPOSITORY = "Interested-Deving-1896/btrfs-dwarfs-framework"


class ManifestError(ValueError):
    """Raised when a blend manifest violates the local contract."""


def validate_manifest(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["manifest root must be a JSON object"]
    required = {"schema_version", "blend_id", "foundation", "target", "capabilities", "sources"}
    missing = sorted(required - data.keys())
    if missing:
        errors.append("missing required fields: " + ", ".join(missing))
        return errors
    if data["schema_version"] != "1.0":
        errors.append("schema_version must be '1.0'")
    blend_id = data["blend_id"]
    if not isinstance(blend_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", blend_id):
        errors.append("blend_id must be a non-empty portable identifier")
    foundation = data["foundation"]
    if not isinstance(foundation, dict) or foundation.get("repository") != FOUNDATION:
        errors.append(f"foundation.repository must be {FOUNDATION}")
    target = data["target"]
    if not isinstance(target, dict):
        errors.append("target must be an object")
    else:
        if target.get("bdfs_repository") != BDFS_REPOSITORY:
            errors.append(f"target.bdfs_repository must be {BDFS_REPOSITORY}")
        if target.get("architecture") not in ARCHITECTURES:
            errors.append("target.architecture must be one of: " + ", ".join(sorted(ARCHITECTURES)))
        for field in ("distribution", "release"):
            if not isinstance(target.get(field), str) or not target[field].strip():
                errors.append(f"target.{field} must be a non-empty string")
    capabilities = data["capabilities"]
    if not isinstance(capabilities, list) or not capabilities:
        errors.append("capabilities must be a non-empty array")
    elif any(not isinstance(item, str) or item not in CAPABILITIES for item in capabilities):
        errors.append("capabilities contains an unsupported capability")
    elif len(set(capabilities)) != len(capabilities):
        errors.append("capabilities must not contain duplicates")
    sources = data["sources"]
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty array")
    else:
        for index, source in enumerate(sources):
            if not isinstance(source, dict):
                errors.append(f"sources[{index}] must be an object")
                continue
            for field in ("name", "kind", "revision"):
                if not isinstance(source.get(field), str) or not source[field].strip():
                    errors.append(f"sources[{index}].{field} must be a non-empty string")
            if source.get("kind") not in {"distro-stage", "package-set", "overlay", "filesystem-artifact"}:
                errors.append(f"sources[{index}].kind is unsupported")
            digest = source.get("digest")
            if digest is not None and not re.fullmatch(r"(sha256:)?[a-fA-F0-9]{64}", str(digest)):
                errors.append(f"sources[{index}].digest must be a SHA-256 hex digest")
    execution = data.get("execution", {})
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
    else:
        if execution.get("mode", "plan-only") not in {"plan-only", "isolated-build"}:
            errors.append("execution.mode is unsupported")
        if execution.get("privileged", False) is not False:
            errors.append("privileged execution is not supported by this scaffold")
        if execution.get("network", "disabled") not in {"disabled", "allowlisted"}:
            errors.append("execution.network is unsupported")
        if execution.get("mode", "plan-only") != "plan-only":
            errors.append("only plan-only mode is implemented")
    return errors


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError(f"{path}: {exc}") from exc


def load_manifest(path: Path) -> dict:
    data = _read_json(path)
    errors = validate_manifest(data)
    if errors:
        raise ManifestError("; ".join(errors))
    return data


def build_plan(manifest: dict) -> dict:
    """Return a deterministic description; deliberately performs no build actions."""
    return {
        "plan_version": "1.0",
        "blend_id": manifest["blend_id"],
        "foundation": manifest["foundation"]["repository"],
        "target": manifest["target"],
        "steps": [
            {"capability": capability, "action": "validate-and-plan", "execution": "not-performed"}
            for capability in manifest["capabilities"]
        ],
        "source_count": len(manifest["sources"]),
        "side_effects": False,
        "privileged": False,
        "build_executed": False,
        "ota_published": False,
    }


def _load_adapter_registry(path: Path) -> dict[str, dict[str, Any]]:
    catalogue = _read_json(path)
    if not isinstance(catalogue, dict) or not isinstance(catalogue.get("adapters"), list):
        raise ManifestError("adapter catalogue must contain an adapters array")
    registry: dict[str, dict[str, Any]] = {}
    for descriptor in catalogue["adapters"]:
        if not isinstance(descriptor, dict) or not isinstance(descriptor.get("adapter_id"), str):
            raise ManifestError("adapter catalogue contains a malformed descriptor")
        if descriptor["adapter_id"] in registry:
            raise ManifestError("adapter catalogue contains duplicate adapter IDs")
        registry[descriptor["adapter_id"]] = {
            "schema_version": "1.0",
            "adapter_id": descriptor["adapter_id"],
            "adapter_version": descriptor.get("adapter_version"),
            "domain": descriptor.get("domain"),
            "input_kinds": descriptor.get("input_kinds"),
            "capabilities": descriptor.get("capabilities"),
            "support_state": descriptor.get("support_state"),
            "execution": descriptor.get("execution"),
        }
    return registry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bdfs-blend", description="Validate and plan BDFS blended namespace manifests.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "plan"):
        command = sub.add_parser(name)
        command.add_argument("manifest", type=Path)
    source = sub.add_parser("validate-source", help="validate one provider-neutral source input against a registered adapter catalogue")
    source.add_argument("source", type=Path)
    source.add_argument("--catalogue", type=Path, default=Path("config/adapter-catalog.research.json"))
    layers = sub.add_parser("resolve-layers", help="produce a read-only layer conflict report")
    layers.add_argument("entries", type=Path)
    layers.add_argument("--resolutions", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command in {"validate", "plan"}:
            manifest = load_manifest(args.manifest)
            result = {"valid": True, "blend_id": manifest["blend_id"]} if args.command == "validate" else build_plan(manifest)
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "validate-source":
            source_data = _read_json(args.source)
            registry = _load_adapter_registry(args.catalogue)
            errors = validate_source_input(source_data, registry)
            if errors:
                print(json.dumps({"valid": False, "errors": errors, "side_effects": False}, indent=2))
                return 2
            print(json.dumps({"valid": True, "normalized": normalize_source_input(source_data, registry), "side_effects": False}, indent=2))
            return 0
        layer_data = _read_json(args.entries)
        entries = layer_data.get("entries") if isinstance(layer_data, dict) else layer_data
        if not isinstance(entries, list):
            raise ManifestError("layer input must be an array or an object containing entries")
        resolutions = _read_json(args.resolutions) if args.resolutions else {}
        if not isinstance(resolutions, dict):
            raise ManifestError("resolutions must be a JSON object mapping paths to winning source IDs")
        result = resolve_layer_conflicts(entries, resolutions)
        print(json.dumps(result, indent=2))
        return 0 if result["ready"] else 3
    except (ManifestError, AdapterError, LayerError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
