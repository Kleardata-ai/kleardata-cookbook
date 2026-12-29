"""Exercise document failures without running snippets or contacting remote sites."""

import pytest

from scripts.check_docs import check_files


@pytest.mark.parametrize(
    ("markdown", "valid"),
    [
        ("[local](target.md)", True),
        ("![image](target.md)", True),
        ("[encoded](file%20name.md#heading)", True),
        ('[title](<file name.md> "A title")', True),
        ("[remote](https://example.invalid/not-available)", True),
        ("[section](#a-section)", True),
        ("```text\n[example](missing.md)\n```", True),
        ("[missing](missing.md)", False),
        ("[outside](../outside.md)", False),
    ],
)
def test_local_links_and_documented_code_examples(tmp_path, markdown, valid):
    (tmp_path / "target.md").write_text("target")
    (tmp_path / "file name.md").write_text("target")
    document = tmp_path / "README.md"
    document.write_text(markdown)
    errors = check_files(tmp_path, [document])
    assert bool(errors) is not valid
    if errors:
        assert "missing local link" in errors[0]


@pytest.mark.parametrize("language", ["sh", "bash", "shell"])
def test_valid_shell_is_only_parsed_never_executed(tmp_path, language):
    marker = tmp_path / "must-not-exist"
    document = tmp_path / "README.md"
    document.write_text(f"```{language}\ntouch '{marker}'\n```\n")
    assert check_files(tmp_path, [document]) == []
    assert not marker.exists()


def test_invalid_shell_and_json_are_both_reported(tmp_path):
    document, fixture = tmp_path / "README.md", tmp_path / "fixture.json"
    document.write_text("```sh\nif true; then\n```\n")
    fixture.write_text('{"broken":')
    errors = check_files(tmp_path, [document, fixture])
    assert errors == ["README.md: invalid shell syntax", "fixture.json: invalid JSON"]


def test_valid_json_is_read_without_modification(tmp_path):
    fixture = tmp_path / "fixture.json"
    text = '{"comments": [], "content": "合成"}\n'
    fixture.write_text(text, encoding="utf-8")
    assert check_files(tmp_path, [fixture]) == []
    assert fixture.read_text(encoding="utf-8") == text
