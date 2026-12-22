import json
import unittest
from pathlib import Path

CATALOGUE = Path(__file__).parents[1] / "config" / "adapter-catalog.research.json"
VALID_STATES = {"implemented", "contract-only", "planned", "unverified", "unavailable"}


class ResearchCatalogueTests(unittest.TestCase):
    def test_catalogue_is_explicitly_non_activating(self):
        data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        self.assertEqual(data["catalogue_state"], "research-inventory-not-activation")
        self.assertTrue(data["policy"]["unknown_adapters_block"])
        self.assertTrue(data["policy"]["non_implemented_adapters_block_execution"])

    def test_adapter_ids_are_unique_and_have_evidence(self):
        data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        adapters = data["adapters"]
        ids = [item["adapter_id"] for item in adapters]
        self.assertEqual(len(ids), len(set(ids)))
        for item in adapters:
            with self.subTest(adapter=item["adapter_id"]):
                self.assertIn(item["support_state"], VALID_STATES)
                self.assertTrue(item["evidence"])
                self.assertFalse(item["execution"]["host_mutation"])
                self.assertFalse(item["execution"]["privileged"])
                self.assertEqual(item["execution"]["network"], "none")

    def test_research_entries_are_not_claimed_implemented(self):
        data = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        self.assertTrue(all(item["support_state"] != "implemented" for item in data["adapters"]))


if __name__ == "__main__":
    unittest.main()
