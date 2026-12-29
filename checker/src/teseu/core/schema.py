"""Validate data against the part of JSON Schema that teseu.schema.json uses, so the schema is the only definition."""

import re

TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "number": (int, float)}
KNOWN = {"$schema", "$id", "$defs", "$ref", "title", "description", "type", "required", "additionalProperties",
         "properties", "items", "minItems", "minLength", "pattern", "enum", "exclusiveMinimum"}


def problems(data, schema: dict, root: dict | None = None, at: str = "") -> list[str]:
    root = root or schema
    if unknown := set(schema) - KNOWN:
        raise ValueError(f"the schema uses {sorted(unknown)}, which this validator does not read")
    if "$ref" in schema:
        return problems(data, root["$defs"][schema["$ref"].rsplit("/", 1)[1]], root, at)
    here = at or "the file"
    if "enum" in schema and not any(data == item and type(data) is type(item) for item in schema["enum"]):
        return [f"{here}: {data!r} is not one of {', '.join(str(item) for item in schema['enum'])}"]
    kind = schema.get("type")
    if kind and (not isinstance(data, TYPES[kind]) or (kind == "number" and isinstance(data, bool))):
        return [f"{here}: is not of type {kind}"]
    out = []
    if isinstance(data, dict):
        names = schema.get("properties", {})
        out += [f"{here}: has no {name!r}" for name in schema.get("required", []) if name not in data]
        for name, value in data.items():
            inside = f"{at}.{name}" if at else name
            if name in names:
                out += problems(value, names[name], root, inside)
            elif schema.get("additionalProperties") is False:
                out.append(f"{inside}: is not a known name")
    elif isinstance(data, list):
        if len(data) < schema.get("minItems", 0):
            out.append(f"{here}: is empty")
        for index, item in enumerate(data):
            out += problems(item, schema.get("items", {}), root, f"{at}[{index}]")
    elif isinstance(data, str):
        if len(data) < schema.get("minLength", 0):
            out.append(f"{here}: is empty")
        if "pattern" in schema and not re.search(schema["pattern"], data):
            out.append(f"{here}: {data!r} does not match {schema['pattern']}")
    elif "exclusiveMinimum" in schema and data <= schema["exclusiveMinimum"]:
        out.append(f"{here}: is not above {schema['exclusiveMinimum']}")
    return out
