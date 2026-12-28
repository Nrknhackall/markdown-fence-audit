from __future__ import annotations
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from markdown_fence_audit import audit
class FenceTests(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory(prefix="markdown fences "); self.path=Path(self.tmp.name)/"doc.md"
 def tearDown(self): self.tmp.cleanup()
 def put(self,text): self.path.write_text(text,encoding="utf-8",newline="")
 def test_backtick_and_tilde_blocks(self):
  self.put("```python\nprint(1)\n```\n~~~mermaid\nflowchart LR\n~~~\n"); r=audit(self.path)
  self.assertTrue(r["ok"]); self.assertEqual(r["closed_blocks"],2); self.assertEqual(r["languages"],{"mermaid":1,"python":1})
 def test_only_cr_lf_and_crlf_are_line_endings(self):
  for separator in ("\u0085", "\u2028", "\u2029", "\v", "\f"):
   with self.subTest(separator=hex(ord(separator))):
    self.put("```\nbody"+separator+"```\n"); r=audit(self.path)
    self.assertFalse(r["ok"])
    self.assertEqual((r["lines"],r["issues"][0]["line"]),(2,1))
  for ending in ("\r", "\n", "\r\n"):
   with self.subTest(ending=repr(ending)):
    self.put("```"+ending+"body"+ending+"```"+ending)
    self.assertTrue(audit(self.path)["ok"])
 def test_closer_must_match_type_and_length(self):
  self.put("````js\n```\n~~~~\n``````\n"); r=audit(self.path); self.assertTrue(r["ok"]); self.assertEqual(r["blocks"][0]["closing_line"],4); self.assertEqual(r["blocks"][0]["content_lines"],2)
 def test_unclosed_fence_reports_open_line_only(self):
  secret="private code"; self.put("before\n  ~~~sh\n"+secret+"\n"); r=audit(self.path)
  self.assertFalse(r["ok"]); self.assertEqual(r["issues"][0]["line"],2); self.assertNotIn(secret,json.dumps(r))
 def test_code_like_lines_inside_block_are_content(self):
  self.put("````text\n~~~\n```\n````\n"); r=audit(self.path); self.assertTrue(r["ok"]); self.assertEqual(r["blocks"][0]["content_lines"],2)
 def test_inline_fence_and_four_space_indent_are_not_openers(self):
  self.put("inline ```code```\n    ```\nplain\n"); r=audit(self.path); self.assertEqual(r["fenced_blocks"],0)
 def test_backtick_in_info_string_is_not_opener(self):
  self.put("```bad`info\ntext\n"); self.assertTrue(audit(self.path)["ok"]); self.assertEqual(audit(self.path)["fenced_blocks"],0)
 def test_closing_fence_allows_only_trailing_whitespace(self):
  self.put("```\nx\n```  \t\n"); self.assertTrue(audit(self.path)["ok"])
 def test_read_only(self):
  self.put("```txt\nx\n```\n"); before=self.path.read_bytes(); audit(self.path); self.assertEqual(self.path.read_bytes(),before)
 def test_invalid_file(self):
  with self.assertRaises(OSError): audit(self.path)
 def test_cli_json_and_unclosed_exit(self):
  self.put("```py\n"); script=str(Path(__file__).resolve().parents[1]/"markdown_fence_audit.py")
  p=subprocess.run([sys.executable,script,str(self.path),"--format","json"],capture_output=True,text=True,encoding="utf-8")
  self.assertEqual(p.returncode,1); self.assertEqual(json.loads(p.stdout)["issues"][0]["code"],"unclosed_fence")
 def test_cli_missing_file_exit_two(self):
  script=str(Path(__file__).resolve().parents[1]/"markdown_fence_audit.py"); p=subprocess.run([sys.executable,script,str(self.path)],capture_output=True,text=True,encoding="utf-8",errors="replace"); self.assertEqual(p.returncode,2)
