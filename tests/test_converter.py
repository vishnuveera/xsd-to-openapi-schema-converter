import json
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from xsd_schema_converter.SchemaConverter import (  # noqa: E402
    convert_xsd_string_to_openapi,
    map_xsd_type_to_json,
)


@pytest.mark.parametrize(
    ("xsd_type", "expected"),
    [
        ("xs:string", ("string", None)),
        ("string", ("string", None)),
        ("xs:int", ("integer", "int32")),
        ("{http://www.w3.org/2001/XMLSchema}long", ("integer", "int64")),
        ("xs:boolean", ("boolean", None)),
        ("xs:decimal", ("number", None)),
        ("xs:float", ("number", "float")),
        ("xs:double", ("number", "double")),
        ("xs:unsignedInt", ("integer", "uint32")),
    ],
)
def test_supported_primitive_type_mappings(xsd_type, expected):
    assert map_xsd_type_to_json(xsd_type) == expected


def test_example_conversion_matches_expected_schema():
    xsd_path = PROJECT_ROOT / "examples" / "basic.xsd"
    expected_path = PROJECT_ROOT / "examples" / "expected_schema.json"

    xsd_content = xsd_path.read_text(encoding="utf-8")
    expected = json.loads(expected_path.read_text(encoding="utf-8"))

    assert convert_xsd_string_to_openapi(xsd_content) == expected


def test_optional_age_is_not_required():
    xsd_path = PROJECT_ROOT / "examples" / "basic.xsd"
    xsd_content = xsd_path.read_text(encoding="utf-8")

    result = convert_xsd_string_to_openapi(xsd_content)
    person_schema = result["components"]["schemas"]["PersonType"]

    assert "Age" in person_schema["properties"]
    assert "Age" not in person_schema.get("required", [])


@pytest.mark.parametrize("content", ["", "   ", None])
def test_empty_xsd_content_is_rejected(content):
    with pytest.raises(ValueError, match="non-empty string"):
        convert_xsd_string_to_openapi(content)


def test_malformed_xsd_is_rejected():
    with pytest.raises(ValueError, match="Failed to parse"):
        convert_xsd_string_to_openapi("<xs:schema")
