# markdown-fence-audit

Check Markdown fenced code blocks for an opening fence that has no matching close. Supports backtick and tilde fences, up to three leading spaces, and CommonMark's rule that a closer must use the same character and be at least as long as the opener. Output contains only line numbers and language labels, never block contents.

```powershell
py .\markdown_fence_audit.py README.md
py .\markdown_fence_audit.py docs\guide.md --format json
```

The scanner follows the line-level fence rules from [CommonMark §4.5](https://spec.commonmark.org/current/#fenced-code-blocks) and treats only CR, LF, and CRLF as line endings. Other Unicode separators remain part of the line. It focuses on document-level fences and does not parse block quote/list containers or implement a full Markdown renderer. Exit codes: `0` all recognized fences close, `1` unclosed fence, `2` file read/encoding error. Requires Python 3.10+.

Test with:

```powershell
py -m unittest discover -s tests -v
```

MIT License. See [LICENSE](LICENSE).
