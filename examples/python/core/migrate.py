"""Each step from one version of the stored data to the next (rule 10).

A step is a pure function: a document in, a document out. A released step is never edited.
A new version adds a step at the end of STEPS.
"""

CURRENT = 2


def step_1_to_2(doc: dict) -> dict:
    """Version 2 renamed "person" to "borrower" and added "returned"."""
    loans = [
        {"item": loan["item"], "borrower": loan["person"], "due": loan["due"], "returned": None}
        for loan in doc["loans"]
    ]
    return {"version": 2, "loans": loans}


STEPS = {1: step_1_to_2}


class NewerData(Exception):
    """The data is newer than this build. Nothing is written."""


def to_current(doc: dict) -> dict:
    version = doc.get("version")
    if not isinstance(version, int) or version < 1:
        raise ValueError(f"the data has no valid version: {version!r}")
    if version > CURRENT:
        raise NewerData(f"the data has version {version} and this build knows {CURRENT}: it writes nothing")
    while doc["version"] < CURRENT:
        doc = STEPS[doc["version"]](doc)
    return doc
