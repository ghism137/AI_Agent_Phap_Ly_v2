"""Validation against the JSON schemas of the specs (spec 002 T007, research R8; spec 001 FR-021).

The schema files are the only source of the rules; nothing is copied into code. Every `*.schema.json` of both
contract folders goes into one registry keyed by `$id`, so `$ref` between files resolves offline.
"""

from __future__ import annotations

import json
from functools import cache

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

from data_paths import REPO_ROOT

CONTRACT_DIRS = (
    REPO_ROOT / "specs" / "001-data-contract" / "contracts",
    REPO_ROOT / "specs" / "002-ingestion-v2" / "contracts",
)
_MAX_MESSAGE = 200  # jsonschema messages repeat the offending value, which can be a whole object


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
        (schema["$id"], Resource.from_contents(schema)) for schema in load_schemas().values()
    )


@cache
def _validator(schema_name: str) -> Draft202012Validator:
    schemas = load_schemas()
    if schema_name not in schemas:
        raise ValueError(f"unknown schema {schema_name!r}; known: {', '.join(sorted(schemas))}")
    return Draft202012Validator(schemas[schema_name], registry=registry())


def validate(schema_name: str, instance: object) -> list[str]:
    """Errors of `instance` as `field.path: message`, sorted and without duplicates; empty means valid."""
    return sorted({_describe(error) for error in _validator(schema_name).iter_errors(instance)})


def _describe(error: ValidationError) -> str:
    path = list(error.absolute_path)
    if error.validator == "required":
        # jsonschema reports a missing property at its parent; name the property itself in the path.
        path += [name for name in error.validator_value if error.message.startswith(f"{name!r} ")]
    message = error.message
    if error.context:  # anyOf/oneOf: the reasons of the branches say more than "not valid under any"
        branches = sorted({_describe(sub) for sub in error.context})
        message = f"matches no allowed form of {error.validator} ({'; '.join(branches)})"
    elif len(message) > _MAX_MESSAGE:
        # Keep both ends: the start shows the value, the end says which rule it broke.
        message = f"{message[:_MAX_MESSAGE // 2]} ... {message[-_MAX_MESSAGE // 2:]}"
    return f"{_dotted(path)}: {message}"


def _dotted(path: list[str | int]) -> str:
    text = ""
    for part in path:
        text += f"[{part}]" if isinstance(part, int) else f".{part}" if text else str(part)
    return text or "(root)"
