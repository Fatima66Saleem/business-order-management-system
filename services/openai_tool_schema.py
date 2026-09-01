"""
Converts a bound Python method into an OpenAI-style "tool" schema
(`{"type": "function", "function": {...}}`), using its type hints and
docstring — the same way google-genai auto-builds Gemini tool
declarations, but written from scratch here since it targets the
OpenAI-compatible tool-calling format used by Groq, GitHub Models,
OpenRouter, and others.
"""
import inspect
import typing

_TYPE_MAP = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
}


def _unwrap_optional(annotation):
    """Return (inner_type, is_optional) for `X | None` / `Optional[X]`."""
    origin = typing.get_origin(annotation)
    if origin is typing.Union:
        args = [a for a in typing.get_args(annotation) if a is not type(None)]
        if len(args) == 1:
            return args[0], True
    return annotation, False


def _json_schema_for_type(annotation) -> dict:
    annotation, _ = _unwrap_optional(annotation)
    if annotation in _TYPE_MAP:
        return {"type": _TYPE_MAP[annotation]}

    origin = typing.get_origin(annotation)
    if origin in (list, typing.List):
        args = typing.get_args(annotation)
        item_type = args[0] if args else str
        if item_type in _TYPE_MAP:
            return {"type": "array", "items": {"type": _TYPE_MAP[item_type]}}
        # list[dict] or anything else -> array of open objects
        return {"type": "array", "items": {"type": "object"}}

    if annotation is dict or origin is dict:
        return {"type": "object"}

    return {"type": "string"}  # safe fallback


def build_tool_schema(func) -> dict:
    """Build one OpenAI-style tool schema dict from a bound method."""
    sig = inspect.signature(func)
    hints = typing.get_type_hints(func)
    doc = inspect.getdoc(func) or ""
    description = doc.strip().split("\n\n")[0].replace("\n", " ").strip()

    properties = {}
    required = []
    for name, param in sig.parameters.items():
        if name == "self":
            continue
        annotation = hints.get(name, str)
        properties[name] = _json_schema_for_type(annotation)
        if param.default is inspect.Parameter.empty:
            required.append(name)

    parameters = {"type": "object", "properties": properties}
    if required:
        parameters["required"] = required

    return {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": description,
            "parameters": parameters,
        },
    }


def build_tool_schemas(funcs: list) -> list[dict]:
    return [build_tool_schema(f) for f in funcs]
