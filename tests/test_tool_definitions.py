from app.models.tools import TOOL_ARGUMENT_MODELS
from app.tools.definitions import TOOL_DEFINITIONS, tool_definitions


def test_catalog_contains_unique_well_formed_function_definitions():
    names = [definition["function"]["name"] for definition in TOOL_DEFINITIONS]

    assert names == list(TOOL_ARGUMENT_MODELS)
    assert len(names) == len(set(names))

    for definition in TOOL_DEFINITIONS:
        function = definition["function"]
        parameters = function["parameters"]
        assert definition["type"] == "function"
        assert function["description"].strip()
        assert parameters["type"] == "object"
        assert parameters["additionalProperties"] is False
        assert set(parameters["required"]).issubset(parameters["properties"])


def test_model_facing_catalog_is_deep_copied():
    definitions = tool_definitions()
    definitions[0]["function"]["parameters"]["properties"]["query"]["description"] = "changed"

    assert TOOL_DEFINITIONS[0]["function"]["parameters"]["properties"]["query"]["description"] != "changed"
