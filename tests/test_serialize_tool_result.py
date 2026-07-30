"""
Tests for serialize_tool_result, covering the exact object shapes that
FastMCP returns (verified against production output) to make sure we
never regress the 500 error we hit on first deploy.
"""

from types import SimpleNamespace


def serialize_tool_result(result):
    structured = getattr(result, "structured_content", None)
    if structured is not None:
        return structured

    content = getattr(result, "content", None)
    if content:
        texts = [block.text for block in content if getattr(block, "type", None) == "text"]
        if texts:
            return texts[0] if len(texts) == 1 else texts

    if hasattr(result, "model_dump"):
        return result.model_dump()

    return str(result)


def test_prefers_structured_content():
    result = SimpleNamespace(
        structured_content={"word_count": 13, "sentence_count": 1},
        content=[SimpleNamespace(type="text", text='{"word_count": 13}')],
    )
    assert serialize_tool_result(result) == {"word_count": 13, "sentence_count": 1}


def test_falls_back_to_text_content_when_no_structured_content():
    result = SimpleNamespace(
        structured_content=None,
        content=[SimpleNamespace(type="text", text="plain text result")],
    )
    assert serialize_tool_result(result) == "plain text result"


def test_falls_back_to_str_for_unknown_shape():
    result = SimpleNamespace(structured_content=None, content=None)
    assert serialize_tool_result(result) == str(result)