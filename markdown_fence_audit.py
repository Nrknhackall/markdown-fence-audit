"""Check line-oriented Markdown fenced code block balance without emitting contents."""
from __future__ import annotations
import argparse,collections,json,re,sys
from pathlib import Path
from typing import Any
_OPEN=re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
_CLOSE=re.compile(r"^( {0,3})(`+|~+)[ \t]*$")

def _markdown_lines(text:str)->list[str]:
    """Split only on Markdown line endings (CR, LF, or CRLF)."""
    if not text:
        return []
    lines=re.split(r"\r\n|\r|\n",text)
    if text.endswith(("\r","\n")):
        lines.pop()  # A final line ending terminates the last line; it adds no line.
    return lines

def audit(path:str|Path)->dict[str,Any]:
    p=Path(path); text=p.read_text(encoding="utf-8-sig")
    lines=_markdown_lines(text); blocks=[]; issues=[]; open_block=None; languages=collections.Counter()
    for number,line in enumerate(lines,1):
        if open_block is None:
            match=_OPEN.match(line)
            if not match: continue
            fence=match.group(2); info=match.group(3).strip(" \t")
            if fence[0]=="`" and "`" in info: continue
            language=info.split(None,1)[0].casefold() if info else "(unspecified)"
            open_block={"fence_character":"backtick" if fence[0]=="`" else "tilde","fence_length":len(fence),"opening_line":number,"language":language,"content_lines":0}
            continue
        close=_CLOSE.match(line)
        if close and close.group(2)[0]==("`" if open_block["fence_character"]=="backtick" else "~") and len(close.group(2))>=open_block["fence_length"]:
            block={**open_block,"closing_line":number}
            blocks.append(block); languages[block["language"]]+=1; open_block=None
        else:
            open_block["content_lines"]+=1
    if open_block is not None:
        issues.append({"code":"unclosed_fence","line":open_block["opening_line"],"fence_character":open_block["fence_character"],"fence_length":open_block["fence_length"]})
    return {"file":str(p),"lines":len(lines),"fenced_blocks":len(blocks)+len(issues),"closed_blocks":len(blocks),"languages":dict(sorted(languages.items())),"blocks":blocks,"issues":issues,"ok":not issues}

def main(argv:list[str]|None=None)->int:
    p=argparse.ArgumentParser(description="Audit Markdown fenced code blocks without printing document text.")
    p.add_argument("file"); p.add_argument("--format",choices=("text","json"),default="text"); a=p.parse_args(argv)
    try: report=audit(a.file)
    except (OSError,UnicodeError) as exc:
        if a.format=="json": print(json.dumps({"file":a.file,"error":str(exc)},ensure_ascii=True,indent=2))
        else: print(f"error: {exc}",file=sys.stderr)
        return 2
    if a.format=="json": print(json.dumps(report,ensure_ascii=True,indent=2))
    else:
        print(f"lines={report['lines']} closed_fences={report['closed_blocks']} open_fences={len(report['issues'])}")
        for block in report["blocks"]: print(f"{block['language']}: lines {block['opening_line']}-{block['closing_line']} ({block['content_lines']} content lines)")
        for issue in report["issues"]: print(f"unclosed {issue['fence_character']} fence opened at line {issue['line']}")
        if report["ok"]: print("all fenced code blocks are closed")
    return 0 if report["ok"] else 1
if __name__=="__main__": raise SystemExit(main())
