"""Breaks to plant in a project's own shape, to prove that the checker sees each one there (rule 18)."""

import posixpath
from dataclasses import replace

from teseu.core.base import Base, Broken, Exempt, matches
from teseu.core.imports import LANGUAGES, extension
from teseu.core.shape import judge

OUTSIDE = {"python": "import teseu_planted_name\n", "go": 'package planted\n\nimport "example.com/teseu-planted"\n', "js": 'import "teseu-planted-name";\n'}
COMPUTED = {"python": 'x = __import__("o" + "s")\n', "js": 'const x = import("o" + "s");\n'}


def plant(base: Base, sources: dict[str, str], files: set[str]) -> list[tuple[str, bool]]:
    """Each planted break with whether it was caught. Nothing is written: the breaks live in these values."""
    out = []

    def caught(rule: int, path: str, text: str) -> bool:
        shape = judge(base, sources | {path: text}, files | {path})
        return any(found.rule == rule and found.file == path for found in shape.findings)

    for part in base.parts:
        if part.place != "core":
            continue
        first = {}
        for path in sorted(files):
            if extension(path) in LANGUAGES and matches(path, part.files) and not matches(path, part.tests):
                first.setdefault(LANGUAGES[extension(path)], path)
        for language, path in first.items():
            new = posixpath.join(posixpath.dirname(path), "teseu_planted" + extension(path))
            if not matches(new, part.files):
                new = path  # the part names its files one by one, so the break goes into one of them
            out.append((f"an import that is not on the list, in {new}", caught(2, new, OUTSIDE[language])))
            if language in COMPUTED:
                out.append((f"a computed import, in {new}", caught(2, new, COMPUTED[language])))
        gone = {path for path in files if matches(path, part.files)}
        try:
            judge(base, sources, files - gone)
            out.append((f"the part {part.name} with no file", False))
        except Broken:
            out.append((f"the part {part.name} with no file", True))
    lost = "teseu_planted_folder/planted.py"
    if not any(matches(lost, part.files + part.tests) for part in base.parts) and not matches(lost, base.ignore):
        out.append(("a source file in no part", caught(1, lost, "")))
    spare = replace(base, exceptions=(*base.exceptions, Exempt(2, "teseu_planted.py", "planted")))
    out.append(("an exception that nothing needs", any(found.rule == 20 and found.file == "teseu_planted.py" for found in judge(spare, sources, files).findings)))
    return out
