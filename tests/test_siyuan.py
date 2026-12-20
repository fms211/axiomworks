"""Exercise the SiYuan CLI through a disposable HTTP loopback mock only."""

import hashlib
import json
import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/axiomworks/skills/siyuan-technical-knowledge/scripts/siyuan.py"
PARENT = "20260101000000-a123456"
WRITTEN = "20260101000001-b123456"
HUMAN = "20260101000002-c123456"
COPY = "20260101000003-d123456"


class MockSiYuan(BaseHTTPRequestHandler):
    """Model the documented v3.8.12 response envelope, block attributes and SQL lag."""

    def log_message(self, format, *args):
        pass

    def do_POST(self):
        state = self.server
        document = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        state.calls.append((self.path, document))
        if self.headers.get("Authorization") != f"Token {state.token}":
            self.reply(None, code=-1)
            return
        if state.fault == "redirect":
            self.send_response(302)
            self.send_header("Location", "/forbidden")
            self.end_headers()
            return
        if state.fault == "error":
            self.reply(None, code=1, message=state.token)
            return
        if self.path == "/api/sqlite/flushTransaction":
            state.index = dict(state.blocks)
            self.reply(None)
        elif self.path == "/api/query/sql":
            if document.get("mode") != "readonly" or not document["stmt"].startswith("SELECT "):
                self.reply(None, code=-1)
                return
            self.reply(self.rows(document["stmt"]))
        elif self.path == "/api/block/getBlockKramdown":
            self.read_block(document["id"])
        elif self.path in ("/api/block/appendBlock", "/api/block/updateBlock"):
            self.write_block(document)
        else:
            self.reply(None, code=-1)

    def rows(self, statement):
        db = sqlite3.connect(":memory:")
        try:
            db.row_factory = sqlite3.Row
            db.execute("CREATE TABLE blocks(id, parent_id, content, markdown, updated)")
            db.executemany(
                "INSERT INTO blocks VALUES(?,?,?,?,?)",
                [(key, parent, text, text, 1) for key, (parent, text) in self.server.index.items()],
            )
            db.execute("PRAGMA query_only = ON")
            return [dict(r) for r in db.execute(statement)]
        finally:
            db.close()

    def read_block(self, block_id):
        state = self.server
        if block_id not in state.blocks:
            self.reply(None, code=1)
            return
        parent, source = state.blocks[block_id]
        if state.fault == "edit_after_read":
            state.blocks[block_id] = (parent, source + "人工补充")
        if state.fault == "wrong_id":
            block_id = COPY
        if state.fault == "corrupt_return":
            source += "\n意外附加内容"
        metadata = f'{{: id="{block_id}" updated="20260101001000"}}'
        self.reply({"id": block_id, "kramdown": source + "\n" + metadata})

    def write_block(self, document):
        state = self.server
        insert = self.path.endswith("appendBlock")
        if document["dataType"] != "markdown":
            self.reply(None, code=1)
            return
        if insert:
            parent, block_id = document["parentID"], WRITTEN
        else:
            if document.get("lockType") is not True:
                self.reply(None, code=1)
                return
            block_id = document["id"]
            parent = state.blocks[block_id][0]
        state.writes.append(block_id)
        state.blocks[block_id] = (parent, document["data"])
        if state.fault == "lost_response":
            self.close_connection = True
            return
        operation = {
            "action": "insert" if insert else "update",
            "id": block_id,
            "parentID": parent if insert else "",
        }
        self.reply([{"doOperations": [operation]}])

    def reply(self, data, code=0, message=""):
        encoded = json.dumps({"data": data, "code": code, "msg": message}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


class SiYuanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), MockSiYuan)
        cls.server.token = secrets.token_hex(16)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=3)
        cls.server.server_close()

    def setUp(self):
        scratch = ROOT / ".local" / "atlas"
        scratch.mkdir(parents=True, exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.note = self.folder / "笔记 draft.md"
        self.note.write_text("采集完成\n\n```text\nsample 42\n```\n", encoding="utf-8")
        self.server.blocks = {PARENT: ("", "测试父块"), HUMAN: (PARENT, "人工备注 dev's 100%")}
        self.server.index = dict(self.server.blocks)
        self.server.calls = []
        self.server.writes = []
        self.server.fault = None

    def cli(self, *args, fail=False, url=None):
        settings = {"TMPDIR": str(self.folder), "TEMP": str(self.folder), "TMP": str(self.folder)}
        proc = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(SCRIPT), "--url", url or self.url, *args],
            env={**os.environ, **settings, "SIYUAN_TOKEN": self.server.token},
            cwd=self.folder,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
        )
        self.assertNotIn(self.server.token, proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, 2 if fail else 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def create(self, fail=False):
        return self.cli(
            "create", PARENT, "--key", "lab.42", "--file", self.note, "--apply", fail=fail
        )

    def update(self, fingerprint, block=WRITTEN, fail=False):
        return self.cli(
            "update",
            block,
            "--key",
            "lab.42",
            "--file",
            self.note,
            "--expect",
            fingerprint,
            "--apply",
            fail=fail,
        )

    def test_offline_demo_and_previews_do_not_contact_server(self):
        self.assertTrue(self.cli("demo")["offline"])
        self.assertTrue(self.cli("create", PARENT, "--key", "lab", "--file", self.note)["offline"])
        preview = self.cli(
            "update", WRITTEN, "--key", "lab", "--file", self.note, "--expect", "0" * 64
        )
        self.assertTrue(preview["offline"])
        self.assertEqual(self.server.calls, [])

    def test_search_treats_punctuation_as_literal_text(self):
        found = self.cli("search", "dev's 100%", "--limit", "2", "--parent", PARENT)
        self.assertEqual([hit["id"] for hit in found["hits"]], [HUMAN])
        self.assertEqual(self.cli("search", "' OR 1=1 --")["hits"], [])
        self.assertEqual(self.server.writes, [])

    def test_create_read_update_and_repeat(self):
        initial = self.create()
        self.assertEqual(initial["status"], "created")
        original = self.cli("read", WRITTEN)
        self.assertTrue(original["managed"])
        self.assertIn("````markdown", original["kramdown"])
        self.assertEqual(
            initial["fingerprint"], hashlib.sha256(original["kramdown"].encode()).hexdigest()
        )
        self.assertEqual(self.create()["status"], "unchanged")
        self.note.write_text("新版本\n结果字段已确认。", encoding="utf-8")
        self.create(fail=True)
        self.update("0" * 64, fail=True)
        updated = self.update(initial["fingerprint"])
        self.assertEqual(updated["status"], "updated")
        self.assertNotEqual(updated["fingerprint"], initial["fingerprint"])
        self.assertEqual(self.update(initial["fingerprint"])["status"], "unchanged")
        self.assertEqual(self.server.writes, [WRITTEN, WRITTEN])
        self.assertIn("新版本", self.cli("read", WRITTEN)["kramdown"])
        self.assertEqual(self.server.blocks[HUMAN][1], "人工备注 dev's 100%")

    def test_human_edits_survive_even_with_a_fresh_fingerprint(self):
        manual = self.cli("read", HUMAN)
        self.assertFalse(manual["managed"])
        self.update(manual["fingerprint"], HUMAN, fail=True)
        self.create()
        original = self.server.blocks[WRITTEN][1]
        self.server.blocks[WRITTEN] = (PARENT, original.replace("采集完成", "这里有手写补充"))
        edited = self.cli("read", WRITTEN)
        self.assertFalse(edited["managed"])
        self.update(edited["fingerprint"], fail=True)
        self.create(fail=True)
        self.assertIn("手写补充", self.server.blocks[WRITTEN][1])
        self.assertEqual(self.server.writes, [WRITTEN])

    def test_changed_after_first_read_is_rejected(self):
        initial = self.create()
        self.note.write_text("新结论", encoding="utf-8")
        self.server.fault = "edit_after_read"
        self.update(initial["fingerprint"], fail=True)
        self.assertEqual(self.server.writes, [WRITTEN])

    def test_lost_response_retries_reconcile_by_key(self):
        self.server.fault = "lost_response"
        self.assertIn("未能确认", self.create(fail=True)["error"])
        self.server.fault = None
        self.assertEqual(self.create()["status"], "unchanged")
        self.assertEqual(self.server.writes, [WRITTEN])

    def test_duplicate_key_or_moved_target_stops_write(self):
        original = self.create()
        self.server.blocks[COPY] = self.server.blocks[WRITTEN]
        self.create(fail=True)
        self.note.write_text("新结论", encoding="utf-8")
        self.update(original["fingerprint"], fail=True)
        del self.server.blocks[COPY]
        self.server.blocks[WRITTEN] = (HUMAN, self.server.blocks[WRITTEN][1])
        self.update(original["fingerprint"], fail=True)
        self.assertEqual(self.server.writes, [WRITTEN])

    def test_concurrent_creates_make_one_block(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(self.create) for _ in range(2)]
            states = sorted(future.result()["status"] for future in futures)
        self.assertEqual(states, ["created", "unchanged"])
        self.assertEqual(self.server.writes, [WRITTEN])

    def test_invalid_inputs_are_rejected_before_http(self):
        for url in (
            "https://example.invalid",
            "http://127.0.0.1@example.invalid",
            self.url + "/other",
        ):
            self.cli("read", PARENT, url=url, fail=True)
        self.cli("read", "note-title", fail=True)
        self.cli("search", "demo", "--limit", "0", fail=True)
        self.cli("search", "demo", "--parent", "'ab'", fail=True)
        self.cli("search", "demo", "--parent", "", fail=True)
        internal = self.folder / "demo.sy"
        internal.write_text("内部模拟数据", encoding="utf-8")
        self.cli("create", PARENT, "--key", "lab", "--file", internal, "--apply", fail=True)
        self.cli("create", PARENT, "--key", "break:key", "--file", self.note, "--apply", fail=True)
        self.note.write_text("", encoding="utf-8")
        self.create(fail=True)
        self.assertEqual(self.server.calls, [])

    def test_server_errors_and_redirects_never_leak_token(self):
        for fault in ("wrong_id", "error", "redirect"):
            self.server.fault = fault
            self.cli("read", HUMAN, fail=True)
        self.assertEqual(len(self.server.calls), 3)
        self.assertEqual(self.server.writes, [])

    def test_readback_mismatch_is_not_reported_as_success(self):
        self.server.fault = "corrupt_return"
        self.assertIn("未能确认", self.create(fail=True)["error"])
        self.assertEqual(self.server.writes, [WRITTEN])


if __name__ == "__main__":
    unittest.main()
