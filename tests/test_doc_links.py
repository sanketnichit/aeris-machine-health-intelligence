from scripts.check_doc_links import broken_links


def test_relative_links_and_fenced_examples(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (tmp_path / "README.md").write_text("# Root")
    guide = docs / "guide.md"
    guide.write_text(
        "[root](../README.md#root)\n"
        "[external](https://example.org/missing)\n"
        "[local](#anchor)\n"
        "[broken](missing.md)\n"
        "```md\n[example](not-a-file.md)\n```\n"
    )
    assert broken_links(tmp_path, [guide]) == ["docs/guide.md:4: missing.md"]
