"""Read what a source file imports. A name that is computed when the program runs cannot be judged, and is COMPUTED."""

import ast
import re

COMPUTED = "a name that is computed when the program runs"
LANGUAGES = {".py": "python", ".go": "go", **dict.fromkeys((".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx"), "js")}
# Source files that this version cannot read. In a core they are a finding, so no core passes unread.
UNREAD = {".swift", ".rs", ".java", ".kt", ".c", ".cc", ".cpp", ".h", ".m", ".rb", ".php", ".cs", ".dart", ".scala", ".ex", ".lua", ".vue", ".svelte"}


def extension(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    return "." + name.rsplit(".", 1)[1] if "." in name[1:] else ""


def python(text: str) -> list[tuple[str, tuple[str, ...]]]:
    """Each import as (module, names). A relative module keeps its leading dots."""
    out = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            out += [(alias.name, ()) for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            out.append(("." * node.level + (node.module or ""), tuple(alias.name for alias in node.names)))
        elif isinstance(node, ast.Name) and node.id == "__import__":
            out.append((COMPUTED, ()))
    return out


GO = re.compile(r'//[^\n]*|/\*.*?\*/|`[^`]*`|"(?:\\.|[^"\\\n])*"|\w+|[^\s\w]', re.S)


def go(text: str) -> list[str]:
    """Go puts every import before the first other declaration."""
    tokens = [token for token in GO.findall(text) if not token.startswith(("//", "/*"))]
    out, at = [], 0
    while at < len(tokens):
        if tokens[at] in ("func", "type", "var", "const"):
            break
        if tokens[at] == "import":
            at += 1
            end = tokens.index(")", at) if tokens[at] == "(" else at + (1 if tokens[at][0] in '"`' else 2)
            out += [token[1:-1] for token in tokens[at:end] if token[0] in '"`']
            at = end
        else:
            at += 1
    return out


JS = re.compile(r"""(?P<skip>//[^\n]*|/\*.*?\*/|\s+)|(?P<string>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(?P<template>`(?:\\.|[^`\\])*`)|(?P<word>[\w$]+)|(?P<other>.)""", re.S)
REGEX = re.compile(r"/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/\w*")
BEFORE_REGEX = {"return", "typeof", "case", "in", "of", "delete", "void", "throw", "new", "else", "do"}


def _js_tokens(text: str) -> list[tuple[str, str]]:
    out, at = [], 0
    while at < len(text):
        # A slash starts a regular expression unless it follows a value, and a quote inside one starts no string.
        value = out and (out[-1][0] in ("string", "template") or (out[-1][0] == "word" and out[-1][1] not in BEFORE_REGEX) or out[-1][1] in (")", "]", "}"))
        found = None if value or text[at] != "/" else REGEX.match(text, at)
        if found:
            out.append(("template", ""))
        else:
            found = JS.match(text, at)
            if found.lastgroup != "skip":
                out.append((found.lastgroup, found.group()))
        at = found.end()
    return out


def js(text: str) -> list[str]:
    tokens = _js_tokens(text) + [("end", "")] * 3
    out = []
    for at, (kind, word) in enumerate(tokens):
        if kind == "template" and re.search(r"\b(?:import|require)\s*\(", word) and "${" in word:
            out.append(COMPUTED)
        if kind != "word" or (at and tokens[at - 1][1] == "."):
            continue
        after, then, last = tokens[at + 1], tokens[at + 2], tokens[at + 3] if at + 3 < len(tokens) else ("end", "")
        if word in ("import", "require") and after[1] == "(":
            out.append(then[1][1:-1] if then[0] == "string" and last[1] in (")", ",") else COMPUTED)
        elif word == "import" and after[0] == "string":
            out.append(after[1][1:-1])
        elif (word == "import" and (after[0] == "word" or after[1] in ("{", "*"))) or (word == "export" and after[1] in ("{", "*")):
            for near in range(at + 1, len(tokens) - 1):
                if tokens[near][1] == ";" or tokens[near][1] == "=" or (near > at + 1 and tokens[near][1] in ("import", "export")):
                    break
                if tokens[near] == ("word", "from") and tokens[near + 1][0] == "string":
                    out.append(tokens[near + 1][1][1:-1])
                    break
    return out
