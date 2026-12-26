"""An offline model of evidence review and audience-scoped retrieval."""

from dataclasses import dataclass
from enum import Enum


class Role(Enum):
    READER = "reader"
    CURATOR = "curator"


@dataclass(frozen=True)
class Evidence:
    source_id: str
    revision: int
    locator: str
    claim: str
    release_allowed: bool


class Catalog:
    """Each decision is bound to one immutable source revision and locator."""

    def __init__(self):
        self.entries = {}
        self.approved = set()
        self.published = set()

    def ingest(self, evidence):
        key = (evidence.source_id, evidence.revision, evidence.locator)
        previous = self.entries.setdefault(key, evidence)
        if previous != evidence:
            raise ValueError("Conflicting evidence requires a new revision")
        return key

    def decide(self, role, key, action):
        if role != Role.CURATOR:
            raise PermissionError("Curator role required")
        item = self.entries[key]
        if action == "approve":
            self.approved.add(key)
        elif action == "publish":
            if key not in self.approved or not item.release_allowed:
                raise PermissionError("Approval and release rights required")
            self.published.add(key)
        elif action == "withdraw":
            self.published.discard(key)
        else:
            raise ValueError("Unknown action")

    def search(self, role, term):
        if role not in (Role.READER, Role.CURATOR):
            raise PermissionError("Unknown role")
        scope = self.published if role == Role.READER else self.entries
        candidates = (self.entries[key] for key in sorted(scope))
        return [
            {"claim": item.claim, "citation": f"{item.source_id} v{item.revision}, {item.locator}"}
            for item in candidates
            if term.casefold() in item.claim.casefold()
        ]


# Fictional extraction results. No recordings, photographs, or models are needed.
SCAN = Evidence("Exhibit guide", 1, "page 4", "The observatory opened in 1982.", True)
AUDIO = Evidence("Oral history", 1, "00:42-00:55", "The observatory opened in 1981.", False)


def example():
    catalog = Catalog()
    for item in (SCAN, AUDIO):
        key = catalog.ingest(item)
        catalog.decide(Role.CURATOR, key, "approve")
        if item == SCAN:
            catalog.decide(Role.CURATOR, key, "publish")
    return catalog


if __name__ == "__main__":
    catalog = example()
    for viewer in (Role.CURATOR, Role.READER):
        print(viewer.value)
        for row in catalog.search(viewer, "observatory"):
            print(f"  {row['claim']} [{row['citation']}]")
