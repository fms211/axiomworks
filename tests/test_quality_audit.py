"""Exercise the public HTML audit CLI on small, offline fixtures."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "plugins/axiomworks/skills/documentation-validation/scripts/audit.py"


class HtmlAuditTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".local" / "quality"
        scratch.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.site = Path(temporary.name) / "site"
        self.site.mkdir()

    def put(self, key, content):
        path = self.site / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def audit(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", AUDIT, self.site, *args], capture_output=True, check=False
        )
        self.assertEqual(result.returncode, expected, result.stderr.decode("utf-8", "replace"))
        if expected == 2:
            self.assertIn("error", json.loads(result.stderr))
        elif "--output" in args:
            self.assertEqual(result.stdout, b"")
            return json.loads(Path(args[args.index("--output") + 1]).read_text(encoding="utf-8"))
        else:
            return json.loads(result.stdout)

    def test_recursive_deployment_base_and_unicode(self):
        self.put(
            "index.html",
            """<h1>站点徽标</h1><main><h1>概览</h1>
            <a href="/portal/guide/?edition=2#%E6%B8%A9%E5%BA%A6">温度</a>
            <a href="guide/index.htm#legacy">锚点</a><a href="intro">简介</a>
            <a href="//example.invalid/test">外站</a><a href="mailto:test@example.invalid">邮件</a>
            <img src="a%20b.jpg" srcset="a%20b.jpg 1x, a2.jpg 2x">
            <template><img src="absent.jpg"><h1>示例</h1></template></main>""",
        )
        self.put(
            "guide/index.htm",
            """<main><h1 id="温度">指南</h1><a name="legacy"></a>
            <a href="../#top">首页</a><a href="#温度">本节</a>
            <script src="../assets/script.js"></script></main>""",
        )
        self.put("intro.html", "<h1>简介</h1>")
        for path in ("a b.jpg", "a2.jpg", "assets/script.js"):
            self.put(path, "")
        result = self.audit(
            "--base",
            "/portal/",
            "--report-id",
            "demo",
            "--revision",
            "2.0",
            "--output",
            self.site.parent / "reports/out.json",
        )
        self.assertEqual(result["report_id"], "demo")
        self.assertEqual(result["revision"], "2.0")
        self.assertEqual(
            result["summary"],
            {
                "pages": 3,
                "links": 5,
                "images": 3,
                "assets": 1,
                "external": 2,
                "issues": 0,
            },
        )
        self.assertNotIn(str(self.site), json.dumps(result, ensure_ascii=False))
        self.assertEqual(result["issues"], [])
        self.assertTrue(all(d["status"] == "unverified" for d in result["dimensions"]))

    def test_all_defects_have_evidence_and_retest(self):
        self.put(
            "bad.html",
            """<main>
            <h1 id="dup">标题一</h1><h1 id="dup">标题二</h1>
            <a href="missing.html">找不到</a><a href="#unknown">位置</a>
            <img src="lost.png"><img alt="缺地址"><a id=" "></a>
            <link rel="stylesheet" href="gone.css"></main>""",
        )
        self.put("no-heading.htm", "<main><h2>标题</h2></main>")
        report = self.audit(expected=1)
        rows = report["issues"]
        self.assertCountEqual(
            (i["rule"] for i in rows),
            [
                "single-h1",
                "single-h1",
                "duplicate-id",
                "missing-links",
                "invalid-id",
                "missing-images",
                "missing-src",
                "missing-fragment",
                "missing-assets",
            ],
        )
        self.assertEqual(len({i["id"] for i in rows}), len(rows))
        for item in rows:
            for key in ("evidence", "path", "line", "suggestion", "retest", "severity"):
                self.assertTrue(item[key])
        self.assertEqual(report["revision"], self.audit(expected=1)["revision"])

    def test_invalid_addresses_and_case_sensitive_paths(self):
        self.put(
            "index.html",
            """<h1>首页</h1><img src="Icon.png">
            <a href="/wrong/index.html">前缀</a><a href="%2E%2E/secrets">越界</a>
            <a href="file:///notes">文件</a><a href="x%00y">空字符</a>
            <a href="..%5Cnotes">反斜杠</a><a href="%FA">编码</a>""",
        )
        self.put("icon.png", "")
        report = self.audit("--base", "/guide/", expected=1)
        rules = [issue["rule"] for issue in report["issues"]]
        self.assertEqual(rules.count("invalid-url"), 6)
        self.assertEqual(rules.count("missing-images"), 1)

    def test_document_base_and_srcset(self):
        self.put(
            "index.html",
            """<head><base href="/docs/dir/"></head><h1>首页</h1>
            <a href="notes.html#intro">介绍</a>
            <picture><source srcset="data:image/png;base64,AAAA 1x, icon.png 2x">
            <img src="icon.png"></picture>""",
        )
        self.put("dir/notes.html", "<h1 id='intro'>介绍</h1>")
        self.put("dir/icon.png", "")
        result = self.audit("--base", "/docs/")
        self.assertEqual(result["summary"]["images"], 2)
        self.assertEqual(result["summary"]["external"], 1)

    def test_unsafe_input_and_output_are_rejected(self):
        self.audit(expected=2)
        self.put("index.html", "<h1>原始内容</h1>")
        for value in ("relative", "/%2e%2e/", "//host/path"):
            self.audit("--base", value, expected=2)
        self.audit("--output", self.site / "index.html", expected=2)
        self.assertEqual(
            (self.site / "index.html").read_text(encoding="utf-8"), "<h1>原始内容</h1>"
        )
        (self.site / "corrupt.html").write_bytes(b"\xff")
        self.audit(expected=2)

    def test_symlinks_are_not_followed(self):
        self.put("index.html", "<h1>首页</h1><a href='outside/document.html'>站外文件</a>")
        outside = self.site.parent / "external"
        outside.mkdir()
        (outside / "document.html").write_text("<h1>外部文件</h1>", encoding="utf-8")
        try:
            (self.site / "outside").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("此平台当前账户不支持创建目录符号链接")
        report = self.audit(expected=1)
        self.assertEqual(report["summary"]["pages"], 1)
        self.assertEqual(report["issues"][0]["rule"], "missing-links")


if __name__ == "__main__":
    unittest.main()
