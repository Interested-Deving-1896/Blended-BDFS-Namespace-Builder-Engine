import copy
import unittest

from bdfs_blend.adapters import AdapterError, normalize_source_input, validate_adapter_descriptor, validate_source_input


IMPLEMENTED = {
    "schema_version": "1.0",
    "adapter_id": "test.synthetic",
    "adapter_version": "1",
    "domain": "fixture",
    "input_kinds": ["rootfs-tree"],
    "capabilities": ["metadata-normalization"],
    "support_state": "implemented",
    "execution": {"network": "none", "host_mutation": False, "privileged": False},
}
SOURCE = {
    "schema_version": "1.0",
    "source_id": "fixture-a",
    "adapter": {"id": "test.synthetic", "version": "1"},
    "identity": {"provider": "fixture", "locator": "fixture://rootfs/a", "revision": "a" * 40, "immutable": True, "digest": "sha256:" + "a" * 64},
    "content": {"kind": "rootfs-tree", "format": "tree-manifest-v1"},
    "target": {"family": "linux", "distribution": "example-os", "release": "1", "architecture": "x86_64"},
    "layer": {"role": "base", "precedence": 10, "merge_policy": "fail-on-conflict"},
    "trust": {"state": "verified", "evidence_ref": "fixture:evidence"},
    "adapter_payload": {"opaque_example": "must-not-be-interpreted-by-core"},
}


class AdapterContractTests(unittest.TestCase):
    def setUp(self):
        self.registry = {"test.synthetic": copy.deepcopy(IMPLEMENTED)}
        self.source = copy.deepcopy(SOURCE)

    def test_descriptor_is_valid(self):
        self.assertEqual(validate_adapter_descriptor(IMPLEMENTED), [])

    def test_normalizes_provider_neutral_fields(self):
        result = normalize_source_input(self.source, self.registry)
        self.assertEqual(result["adapter_id"], "test.synthetic")
        self.assertEqual(result["content_kind"], "rootfs-tree")
        self.assertEqual(result["precedence"], 10)
        self.assertEqual(result["adapter_payload"], {"opaque_example": "must-not-be-interpreted-by-core"})

    def test_unknown_adapter_fails_closed(self):
        self.source["adapter"]["id"] = "unknown.adapter"
        self.assertTrue(any("unknown adapter" in e for e in validate_source_input(self.source, self.registry)))

    def test_contract_only_adapter_is_not_accepted_as_implemented(self):
        self.registry["test.synthetic"]["support_state"] = "contract-only"
        self.assertTrue(any("not implemented" in e for e in validate_source_input(self.source, self.registry)))

    def test_unverified_source_is_blocked(self):
        self.source["trust"]["state"] = "unverified"
        self.assertTrue(any("not verified" in e for e in validate_source_input(self.source, self.registry)))

    def test_mutable_or_missing_revision_is_blocked(self):
        self.source["identity"]["revision"] = "main"
        self.assertTrue(any("identity.revision" in e for e in validate_source_input(self.source, self.registry)))
        self.source["identity"]["revision"] = "a" * 40
        self.source["identity"]["immutable"] = False
        self.assertTrue(any("identity.immutable" in e for e in validate_source_input(self.source, self.registry)))
        del self.source["identity"]["revision"]
        self.assertTrue(any("identity.revision" in e for e in validate_source_input(self.source, self.registry)))

    def test_undeclared_content_kind_is_blocked(self):
        self.source["content"]["kind"] = "arbitrary-shell"
        self.assertTrue(any("not declared" in e for e in validate_source_input(self.source, self.registry)))

    def test_adapter_version_mismatch_is_blocked(self):
        self.source["adapter"]["version"] = "2"
        self.assertTrue(any("version does not match" in e for e in validate_source_input(self.source, self.registry)))

    def test_invalid_digest_is_blocked(self):
        self.source["identity"]["digest"] = "sha256:bad"
        self.assertTrue(any("identity.digest" in e for e in validate_source_input(self.source, self.registry)))

    def test_non_privileged_and_non_mutating_adapter_required(self):
        self.registry["test.synthetic"]["execution"]["host_mutation"] = True
        self.assertTrue(any("host_mutation" in e for e in validate_source_input(self.source, self.registry)))
        with self.assertRaises(AdapterError):
            normalize_source_input(self.source, self.registry)


if __name__ == "__main__":
    unittest.main()
