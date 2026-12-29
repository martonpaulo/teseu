"""Which parts a change touches, and why (rule 17)."""

from teseu.core.base import Base, matches


def select(base: Base, changed: list[str], used: dict[str, set[str]], base_file: str) -> tuple[dict[str, str], list[str]]:
    """The reason to run each touched part, and the changed files that belong to no part."""
    why: dict[str, str] = {}
    if base_file in changed:
        return {part.name: f"{base_file} changed" for part in base.parts}, []
    loose = []
    for path in changed:
        holders = [part for part in base.parts if matches(path, part.files + part.tests + part.reads)]
        for part in holders:
            verb = "changed" if matches(path, part.files + part.tests) else "changed, and the part reads it"
            why.setdefault(part.name, f"{path} {verb}")
        if not holders:
            loose.append(path)
    # A part also runs when one that it uses is touched, through as many parts as it takes.
    news = True
    while news:
        news = False
        for part in base.parts:
            reached = sorted((set(part.uses) | used.get(part.name, set())) & set(why))
            if part.name not in why and reached:
                why[part.name] = f"it uses {reached[0]}, which is touched"
                news = True
    return {part.name: why[part.name] for part in base.parts if part.name in why}, loose
