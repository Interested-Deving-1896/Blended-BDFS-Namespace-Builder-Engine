import unittest

from bdfs_blend.layers import LayerError, resolve_layer_conflicts


class LayerResolutionTests(unittest.TestCase):
    def setUp(self):
        self.base = {"path": "usr/bin/tool", "source_id": "base", "object_type": "file", "digest": "sha256:aaa", "precedence": 10}
        self.overlay = {"path": "usr/bin/tool", "source_id": "overlay", "object_type": "file", "digest": "sha256:bbb", "precedence": 20}

    def test_identical_content_is_coalesced(self):
        same = dict(self.base, source_id="overlay")
        result = resolve_layer_conflicts([self.base, same])
        self.assertTrue(result["ready"])
        self.assertEqual(result["selected"][0]["resolution"], "identical-content-coalesced")
        self.assertEqual(result["selected"][0]["contributors"], ["base", "overlay"])

    def test_different_content_blocks_by_default(self):
        result = resolve_layer_conflicts([self.base, self.overlay])
        self.assertFalse(result["ready"])
        self.assertEqual(result["conflicts"][0]["kind"], "content-or-type-collision")

    def test_explicit_higher_precedence_override(self):
        result = resolve_layer_conflicts([self.base, self.overlay], {"usr/bin/tool": "overlay"})
        self.assertTrue(result["ready"])
        self.assertEqual(result["selected"][0]["source_id"], "overlay")

    def test_equal_precedence_cannot_be_overridden(self):
        peer = dict(self.overlay, precedence=10)
        result = resolve_layer_conflicts([self.base, peer], {"usr/bin/tool": "overlay"})
        self.assertFalse(result["ready"])
        self.assertEqual(result["conflicts"][0]["kind"], "winner-not-strictly-higher-precedence")

    def test_file_parent_collision_is_structural_blocker(self):
        parent = dict(self.base, path="usr/bin", digest="sha256:parent")
        result = resolve_layer_conflicts([parent, self.overlay])
        self.assertFalse(result["ready"])
        self.assertTrue(any(item["kind"] == "structural-parent-collision" for item in result["conflicts"]))

    def test_path_traversal_is_rejected(self):
        unsafe = dict(self.base, path="../../etc/passwd")
        with self.assertRaises(LayerError):
            resolve_layer_conflicts([unsafe])

    def test_absolute_and_backslash_paths_are_rejected(self):
        for path in ("/etc/passwd", "usr\\bin\\tool", "C:/Windows"):
            with self.subTest(path=path), self.assertRaises(LayerError):
                resolve_layer_conflicts([dict(self.base, path=path)])

    def test_relative_symlink_escape_is_rejected(self):
        link = dict(self.base, path="usr/lib/link", object_type="symlink", symlink_target="../../../../etc/shadow")
        with self.assertRaises(LayerError):
            resolve_layer_conflicts([link])

    def test_namespace_rooted_symlink_is_preserved(self):
        link = dict(self.base, path="usr/lib/libc.so", object_type="symlink", symlink_target="/usr/lib/libc.so.6")
        result = resolve_layer_conflicts([link])
        self.assertTrue(result["ready"])
        self.assertEqual(result["selected"][0]["symlink_target"], "/usr/lib/libc.so.6")

    def test_plan_never_writes(self):
        result = resolve_layer_conflicts([self.base])
        self.assertFalse(result["side_effects"])
        self.assertFalse(result["writes_performed"])


if __name__ == "__main__":
    unittest.main()
