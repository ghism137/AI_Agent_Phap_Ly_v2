"""Validation against the JSON schemas of the specs (spec 002 T007, research R8; spec 001 FR-021).

The schema files are the only source of the rules; nothing is copied into code. Every `*.schema.json` of both
contract folders goes into one registry keyed by `$id`, so `$ref` between files resolves offline.

Error messages name the field and the broken rule, never the value: values can be quotes of the law.
`pattern` is matched as the schemas mean it (ECMA): `$` is the very end and `\\d` is 0-9 only.
"""

from __future__ import annotations

import json
import re
from functools import cache

from jsonschema import Draft202012Validator, validators
from jsonschema.exceptions import ValidationError
from referencing import Registry
from referencing.jsonschema import DRAFT202012

from data_paths import REPO_ROOT

CONTRACT_DIRS = (
    REPO_ROOT / "specs" / "001-data-contract" / "contracts",
    REPO_ROOT / "specs" / "002-ingestion-v2" / "contracts",
)
_MAX_NAME = 40  # a longer unknown key may be a quote pasted in the wrong place
# Parts of a pattern that matter when translating it: an escape, a character class, the end anchor.
_PATTERN_TOKEN = re.compile(r"\\.|\[(?:\\.|[^\]\\])*\]|\$")


@cache
def load_schemas() -> dict[str, dict]:
    """All contract schemas by file name (`chunk.schema.json`)."""
    schemas: dict[str, dict] = {}
    for folder in CONTRACT_DIRS:
        for path in sorted(folder.glob("*.schema.json")):
            if path.name in schemas:
                raise ValueError(f"two contract schemas are named {path.name}")
            schemas[path.name] = json.loads(path.read_text(encoding="utf-8"))
    return schemas


@cache
def registry() -> Registry:
    """Registry of the contract schemas by `$id`."""
    return Registry().with_resources(
        (schema["$id"], DRAFT202012.create_resource(_without_dialect(schema))) for schema in load_schemas().values()
    )


def _without_dialect(schema: dict) -> dict:
    # With "$schema" left in, jsonschema follows a `$ref` with its own validator and drops our `pattern`.
    return {key: value for key, value in schema.items() if key != "$schema"}


def _ecma(pattern: str) -> str:
    def translate(match: re.Match[str]) -> str:
        token = match[0]
        if token == "$":
            return r"\Z"
        if token.startswith("["):
            return token.replace(r"\d", "0-9")
        return "[0-9]" if token == r"\d" else token

    return _PATTERN_TOKEN.sub(translate, pattern)


def _pattern(validator, pattern, instance, schema):
    if validator.is_type(instance, "string") and not re.search(_ecma(pattern), instance):
        yield ValidationError("pattern")


_Validator = validators.extend(Draft202012Validator, {"pattern": _pattern})


@cache
def _validator(schema_name: str):
    schemas = load_schemas()
    if schema_name not in schemas:
        raise ValueError(f"unknown schema {schema_name!r}; known: {', '.join(sorted(schemas))}")
    return _Validator(_without_dialect(schemas[schema_name]), registry=registry())


def validate(schema_name: str, instance: object) -> list[str]:
    """Errors of `instance` as `field.path: broken rule`, sorted and without duplicates; empty means valid."""
    return sorted({_describe(error) for error in _validator(schema_name).iter_errors(instance)})


def _describe(error: ValidationError) -> str:
    """One error from the path and the schema's side of the rule only (never `error.message`, which has the value)."""
    path = list(error.absolute_path)
    rule, expected = error.validator, error.validator_value
    if rule == "required":
        # jsonschema reports a missing property at its parent; name the property itself in the path.
        path += [name for name in expected if error.message.startswith(f"{name!r} ")]
        message = "thiếu trường bắt buộc"
    elif error.context:  # anyOf/oneOf: the reasons of the branches say more than "not valid under any"
        message = f"không đúng dạng nào của {rule} ({'; '.join(sorted({_describe(sub) for sub in error.context}))})"
    elif rule == "type":
        message = f"sai kiểu, cần {expected if isinstance(expected, str) else ' hoặc '.join(expected)}"
    elif rule in ("enum", "const"):
        message = f"không thuộc danh sách cho phép: {expected}"
    elif rule == "pattern":
        message = f"không khớp mẫu {expected}"
    elif rule == "additionalProperties":
        known, patterns = error.schema.get("properties", {}), error.schema.get("patternProperties", {})
        unknown = [key for key in error.instance if key not in known and not any(re.search(p, key) for p in patterns)]
        names = ", ".join(sorted(key for key in unknown if len(key) <= _MAX_NAME))
        message = f"có {len(unknown)} khóa không được phép" + (f": {names}" if names else "")
    elif rule == "uniqueItems":
        message = "có phần tử trùng nhau"
    else:
        message = f"vi phạm {rule}" + (f" = {expected}" if isinstance(expected, int) else "")
    if "propertyNames" in error.absolute_schema_path:
        message = f"tên khóa {message}"
    return f"{_dotted(path)}: {message}"


def _dotted(path: list[str | int]) -> str:
    text = ""
    for part in path:
        if isinstance(part, str) and len(part) > _MAX_NAME:
            part = "<khóa dài>"
        text += f"[{part}]" if isinstance(part, int) else f".{part}" if text else str(part)
    return text or "(root)"
