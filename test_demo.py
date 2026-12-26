"""Acceptance tests against fictional sources."""

from dataclasses import replace
import unittest

from demo import AUDIO, SCAN, Catalog, Role, example


class LibraryTests(unittest.TestCase):
    def test_conflicting_claims_retain_independent_evidence(self):
        rows = example().search(Role.CURATOR, "OBSERVATORY")
        self.assertEqual({r["claim"] for r in rows}, {SCAN.claim, AUDIO.claim})
        self.assertEqual(len({r["citation"] for r in rows}), 2)

    def test_reader_sees_only_the_public_claim_and_citation(self):
        catalog = example()
        self.assertEqual(catalog.search(Role.READER, "observatory"), [
            {"claim": SCAN.claim, "citation": "Exhibit guide v1, page 4"}
        ])
        self.assertEqual(catalog.search(Role.READER, "1981"), [])

    def test_approval_alone_cannot_release_a_restricted_source(self):
        catalog = example()
        with self.assertRaises(PermissionError):
            catalog.decide(Role.CURATOR, catalog.ingest(AUDIO), "publish")

    def test_required_review_and_curator_role(self):
        catalog = Catalog()
        key = catalog.ingest(SCAN)
        with self.assertRaises(PermissionError):
            catalog.decide(Role.CURATOR, key, "publish")
        with self.assertRaises(PermissionError):
            catalog.decide(Role.READER, key, "approve")
        with self.assertRaises(PermissionError):
            catalog.search(None, "observatory")

    def test_replaying_an_input_is_safe_but_overwriting_is_rejected(self):
        catalog = Catalog()
        key = catalog.ingest(SCAN)
        self.assertEqual(catalog.ingest(SCAN), key)
        with self.assertRaises(ValueError):
            catalog.ingest(replace(SCAN, claim="Changed text"))
        self.assertEqual(catalog.entries[key], SCAN)

    def test_new_revision_does_not_inherit_approval(self):
        catalog = example()
        key = catalog.ingest(replace(SCAN, revision=2))
        with self.assertRaises(PermissionError):
            catalog.decide(Role.CURATOR, key, "publish")
        self.assertEqual(len(catalog.search(Role.READER, "observatory")), 1)

    def test_withdrawal_preserves_the_evidence(self):
        catalog = example()
        catalog.decide(Role.CURATOR, catalog.ingest(SCAN), "withdraw")
        self.assertEqual(catalog.search(Role.READER, "observatory"), [])
        self.assertEqual(len(catalog.search(Role.CURATOR, "observatory")), 2)
