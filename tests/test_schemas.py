from factcheck_mas.models import FinalVerdict, json_schema_dict


def test_schema_is_strict_for_objects() -> None:
    schema = json_schema_dict(FinalVerdict)

    def walk(node: object) -> None:
        if isinstance(node, dict):
            if node.get("type") == "object" and "properties" in node:
                assert node.get("additionalProperties") is False
                assert set(node.get("required", [])) == set(node["properties"].keys())
            for value in node.values():
                walk(value)
        if isinstance(node, list):
            for value in node:
                walk(value)

    walk(schema)
