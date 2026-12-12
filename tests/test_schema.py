import pytest

from llm_output_extract import SchemaError, validate


def msgs(v, s):
    return [str(e) for e in validate(v, s)]


def test_valid_object():
    s = {"type": "object", "required": ["a"], "properties": {"a": {"type": "string"}}}
    assert validate({"a": "x"}, s) == []


def test_required_and_types():
    s = {"type": "object", "required": ["a", "b"], "properties": {"a": {"type": "integer"}}}
    out = msgs({"a": "1"}, s)
    assert "$.a: expected integer, got string" in out
    assert "$: missing required property 'b'" in out


def test_boolean_is_not_integer():
    assert msgs(True, {"type": "integer"}) == ["$: expected integer, got boolean"]
    assert validate(True, {"type": "boolean"}) == []


def test_integer_valued_float_counts_as_integer():
    assert validate(2.0, {"type": "integer"}) == []
    assert validate(2, {"type": "number"}) == []


def test_type_list_nullable():
    assert validate(None, {"type": ["string", "null"]}) == []
    assert validate(3, {"type": ["string", "null"]})


def test_enum_const():
    assert validate("a", {"enum": ["a", "b"]}) == []
    assert validate("c", {"enum": ["a", "b"]})
    assert validate(1, {"enum": [True]})  # True is not 1
    assert validate({"x": 1}, {"const": {"x": 1}}) == []


def test_numeric_bounds():
    assert validate(5, {"minimum": 5, "maximum": 5}) == []
    assert validate(4, {"minimum": 5})
    assert validate(5, {"exclusiveMinimum": 5})
    assert validate(5, {"minimum": 5, "exclusiveMinimum": True})
    assert validate(6, {"exclusiveMaximum": 6})
    assert validate(0.3, {"multipleOf": 0.1}) == []
    assert validate(0.35, {"multipleOf": 0.1})


def test_strings():
    assert validate("ab", {"minLength": 3})
    assert validate("abcd", {"maxLength": 3})
    assert validate("abc-123", {"pattern": "^[a-z]+-[0-9]+$"}) == []
    assert validate("ABC", {"pattern": "^[a-z]+$"})


def test_arrays():
    assert validate([1], {"minItems": 2})
    assert validate([1, 2, 3], {"maxItems": 2})
    assert validate([1, 2, 1], {"uniqueItems": True})
    assert msgs([1, "a"], {"items": {"type": "integer"}}) == ['$[1]: expected integer, got string']
    assert validate(["a", 1], {"prefixItems": [{"type": "string"}, {"type": "integer"}]}) == []
    assert validate([[1, 1]], {"items": {"uniqueItems": True}})


def test_additional_properties():
    s = {"properties": {"a": {}}, "additionalProperties": False}
    assert msgs({"a": 1, "b": 2}, s) == ["$.b: unexpected property 'b'"]
    assert validate({"a": 1, "b": "x"}, {"properties": {"a": {}}, "additionalProperties": {"type": "integer"}})
    assert validate({"x-1": 1}, {"patternProperties": {"^x-": {"type": "string"}}})


def test_property_path_quoting():
    s = {"properties": {"odd key": {"type": "integer"}}}
    assert msgs({"odd key": "x"}, s) == ['$["odd key"]: expected integer, got string']


def test_combinators():
    assert validate(1, {"anyOf": [{"type": "string"}, {"type": "integer"}]}) == []
    assert validate(1.5, {"anyOf": [{"type": "string"}, {"type": "integer"}]})
    assert validate("x", {"oneOf": [{"type": "string"}]}) == []
    assert validate(1, {"not": {"type": "string"}}) == []
    assert validate(1, {"allOf": [{"type": "integer"}, {"minimum": 2}]})
    s = {"if": {"type": "integer"}, "then": {"minimum": 0}}
    assert validate(-1, s)
    assert validate(-1.5, s) == []


def test_dependent_required():
    s = {"dependentRequired": {"card": ["billing_address"]}}
    assert validate({"card": "x"}, s)
    assert validate({"card": "x", "billing_address": "y"}, s) == []


def test_refs():
    s = {"type": "array", "items": {"$ref": "#/$defs/node"},
         "$defs": {"node": {"type": "object", "properties": {"child": {"$ref": "#/$defs/node"}}}}}
    assert validate([{"child": {"child": {}}}], s) == []
    assert validate([{"child": 3}], s)
    assert validate(1, {"$ref": "#/definitions/x", "definitions": {"x": {"type": "string"}}})


def test_bad_schemas():
    with pytest.raises(SchemaError):
        validate(1, {"$ref": "https://example.com/schema.json"})
    with pytest.raises(SchemaError):
        validate(1, {"$ref": "#/$defs/missing"})
    with pytest.raises(SchemaError):
        validate("x", {"pattern": "("})
    with pytest.raises(SchemaError):
        validate(1, ["not", "a", "schema"])
    with pytest.raises(SchemaError):
        validate(1, {"$ref": "#"})  # infinite loop is stopped by the depth limit


def test_boolean_schemas():
    assert validate(1, True) == []
    assert validate(1, False)


def test_unknown_keywords_and_formats_ignored():
    assert validate("not-an-email", {"type": "string", "format": "email", "x-custom": 1}) == []
