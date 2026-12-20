"""Preview and reconcile one independent AxiomWorks block via a local SiYuan API."""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

DEFAULT_URL = "http://127.0.0.1:6806"
BLOCK_ID = re.compile(r"[0-9]{14}-[a-z0-9]{7}")
KEY = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}")
DIGEST = re.compile(r"[a-f0-9]{64}")
MAX_RESPONSE = 4 * 1024 * 1024
MAX_NOTE = 256 * 1024
FENCE = "```"
HEADER = re.compile(
    r"<!-- axiomworks:v1:([0-9]{14}-[a-z0-9]{7}):([a-zA-Z0-9_.-]+):([a-f0-9]{64}) -->"
)
# Reject custom attributes as possible human edits. Built-in attributes are part
# of the full revision fingerprint, including their original order.
ATTRIBUTES = re.compile(r'\{:(?: (?:id="[0-9]{14}-[a-z0-9]{7}"|updated="[0-9]{14}"))+ ?\}')


class KnowledgeError(Exception):
    """A diagnostic that can be printed without the token or a service response."""


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_id(value: object) -> str:
    if not isinstance(value, str) or not BLOCK_ID.fullmatch(value):
        raise KnowledgeError("块 ID 应为 14 位数字、连字符和 7 位小写字母或数字。")
    return value


def local_address(url: str) -> tuple[str, int]:
    match = re.fullmatch(r"http://(127\.0\.0\.1|localhost|\[::1\])(?::([0-9]{1,5}))?/?", url)
    if not match:
        raise KnowledgeError("仅支持本机 HTTP 回环地址 127.0.0.1、localhost 或 [::1]。")
    port = int(match[2] or 80)
    if not 1 <= port <= 65535:
        raise KnowledgeError("端口超出范围。")
    return ("::1" if match[1] == "[::1]" else "127.0.0.1"), port


class SiYuan:
    def __init__(self, address: tuple[str, int]):
        self.address = address
        self.headers = {"Content-Type": "application/json"}
        token = os.environ.get("SIYUAN_TOKEN", "")
        if token:
            if not re.fullmatch(r"[!-~]+", token):
                raise KnowledgeError("SIYUAN_TOKEN 格式无效。")
            self.headers["Authorization"] = "Token " + token

    def post(self, path: str, payload: dict):
        host, port = self.address
        # HTTPConnection does not consult proxy variables or follow redirects.
        conn = http.client.HTTPConnection(host, port, timeout=5)
        try:
            conn.request("POST", path, json.dumps(payload).encode("utf-8"), self.headers)
            reply = conn.getresponse()
            if reply.status != 200:
                raise KnowledgeError(f"本机思源请求失败，HTTP {reply.status}。")
            raw = reply.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                raise KnowledgeError("本机响应过大，请缩小查询范围。")
            result = json.loads(raw.decode("utf-8"))
        except (OSError, http.client.HTTPException, ValueError, RecursionError) as exc:
            raise KnowledgeError("本机思源通信失败或响应格式无效。") from exc
        finally:
            conn.close()
        if not isinstance(result, dict) or type(result.get("code")) is not int:
            raise KnowledgeError("本机思源返回了未知响应。")
        if result["code"] != 0:
            raise KnowledgeError(f"思源接口 {path} 报告错误，代码 {result['code']}。")
        if "data" not in result or result.get("truncated"):
            raise KnowledgeError("本机思源返回的数据不完整。")
        return result["data"]

    def query(self, stmt: str) -> list[dict]:
        rows = self.post("/api/query/sql", {"stmt": stmt, "mode": "readonly"})
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise KnowledgeError("本机思源查询未返回完整的行列表。")
        return rows

    def search(self, term: str, limit: int, parent: str | None) -> dict:
        if not term.strip() or len(term) > 256 or "\0" in term or not 1 <= limit <= 100:
            raise KnowledgeError("请使用 1–256 个字符的检索词，结果上限为 1–100。")
        # A literal UTF-8 needle avoids SQL and LIKE metacharacters.
        needle = term.encode("utf-8").hex()
        where = f"instr(content, CAST(X'{needle}' AS TEXT)) > 0"
        if parent is not None:
            where += f" AND parent_id = '{check_id(parent)}'"
        rows = self.query(
            "SELECT id, parent_id, substr(content, 1, 160) AS excerpt FROM blocks "
            f"WHERE {where} ORDER BY updated DESC, id LIMIT {limit}"
        )
        hits = []
        for row in rows:
            if not isinstance(row.get("excerpt"), str) or (
                parent is not None and row.get("parent_id") != parent
            ):
                raise KnowledgeError("查询结果与指定范围不符。")
            hits.append({"id": check_id(row.get("id")), "excerpt": row["excerpt"][:160]})
        return {"status": "search", "hits": hits[:limit]}

    def read(self, block_id: str) -> dict:
        data = self.post("/api/block/getBlockKramdown", {"id": check_id(block_id)})
        if not isinstance(data, dict) or data.get("id") != block_id:
            raise KnowledgeError("回读的块 ID 与请求不一致。")
        source = data.get("kramdown")
        if not isinstance(source, str):
            raise KnowledgeError("缺少块的 Kramdown 原文。")
        return {"id": block_id, "fingerprint": sha256(source), "kramdown": source}

    def find_managed(self, parent: str, key: str) -> str | None:
        # Block-tree writes can become visible before their SQL index entries.
        self.post("/api/sqlite/flushTransaction", {})
        marker = f"axiomworks:v1:{parent}:{key}:"
        rows = self.query(
            f"SELECT id FROM blocks WHERE parent_id = '{parent}' "
            f"AND instr(markdown, '{marker}') > 0 ORDER BY id LIMIT 2"
        )
        if len(rows) > 1:
            raise KnowledgeError("同一父块下有多个同标识条目，请先核对。")
        return check_id(rows[0].get("id")) if rows else None


def make_source(parent: str, key: str, body: str) -> str:
    # Pick a fence that cannot be closed by the supplied note.
    longest = max((len(run) for run in re.findall(r"`+", body)), default=0)
    fence = "`" * max(3, longest + 1)
    header = f"<!-- axiomworks:v1:{parent}:{key}:{sha256(body)} -->"
    return f"{fence}markdown\n{header}\n{body}\n{fence}"


def inspect_managed(record: dict) -> tuple[str, str, str] | None:
    source = record["kramdown"].replace("\r\n", "\n").rstrip("\n")
    head, separator, remainder = source.partition("\n")
    if not separator or not head.startswith(FENCE):
        return None
    header, _, _ = remainder.partition("\n")
    match = HEADER.fullmatch(header)
    if not match or not KEY.fullmatch(match[2]):
        return None
    parent, key, _ = match.groups()
    last_line = source.rsplit("\n", 1)[-1]
    if ATTRIBUTES.fullmatch(last_line):
        if f'id="{record["id"]}"' not in last_line:
            return None
        source = source.rsplit("\n", 1)[0].rstrip("\n")
    body = source.split("\n", 2)[-1].rsplit("\n", 1)[0]
    if not body.strip() or source != make_source(parent, key, body):
        return None
    return parent, key, body


def checked_block(api: SiYuan, block_id: str, key: str) -> tuple[dict, str, str]:
    record = api.read(block_id)
    managed = inspect_managed(record)
    if not managed or managed[1] != key:
        raise KnowledgeError("条目归属不符、含个人属性或有人工改动。")
    return record, managed[0], managed[2]


def result(status: str, record: dict) -> dict:
    return {"status": status, "id": record["id"], "fingerprint": record["fingerprint"]}


def write_once(api: SiYuan, parent: str, key: str, body: str, target: str | None) -> dict:
    payload = {"dataType": "markdown", "data": make_source(parent, key, body)}
    if target:
        payload.update(id=target, lockType=True)
        path, action, status = "/api/block/updateBlock", "update", "updated"
    else:
        payload.update(parentID=parent)
        path, action, status = "/api/block/appendBlock", "insert", "created"

    try:
        response = api.post(path, payload)
        if (
            not isinstance(response, list)
            or len(response) != 1
            or not isinstance(response[0], dict)
        ):
            raise KnowledgeError("写入响应缺少事务。")
        operations = response[0].get("doOperations")
        if (
            not isinstance(operations, list)
            or len(operations) != 1
            or not isinstance(operations[0], dict)
        ):
            raise KnowledgeError("写入响应缺少单块操作。")
        operation = operations[0]
        actual_id = check_id(operation.get("id"))
        if operation.get("action") != action or (target and actual_id != target):
            raise KnowledgeError("写入操作或块 ID 有误。")
        if not target and operation.get("parentID") != parent:
            raise KnowledgeError("新块位置有误。")
        record, found_parent, existing_body = checked_block(api, actual_id, key)
        if (
            found_parent != parent
            or existing_body != body
            or api.find_managed(parent, key) != actual_id
        ):
            raise KnowledgeError("回读内容或索引位置有误。")
    except KnowledgeError as exc:
        # Never resend a mutation automatically after an ambiguous response.
        raise KnowledgeError("写入结果未能确认，请先按标识或块 ID 核对现状。" + str(exc)) from exc
    return result(status, record)


def reconcile(api: SiYuan, args: argparse.Namespace, body: str) -> dict:
    if args.command == "create":
        parent = args.block_id
        existing = api.find_managed(parent, args.key)
        if existing:
            record, recorded_parent, previous = checked_block(api, existing, args.key)
            if recorded_parent == parent and previous == body:
                return result("unchanged", record)
            raise KnowledgeError("条目标识已占用。请读取现有块后按指纹更新。")
        parents = api.query(f"SELECT id FROM blocks WHERE id = '{parent}' LIMIT 1")
        if len(parents) != 1 or parents[0].get("id") != parent:
            raise KnowledgeError("目标父块不存在或不可见。")
        return write_once(api, parent, args.key, body, None)

    target = args.block_id
    record, parent, previous = checked_block(api, target, args.key)
    if api.find_managed(parent, args.key) != target:
        raise KnowledgeError("目标块已移动，或当前索引与目标不一致。")
    if previous == body:
        return result("unchanged", record)
    if record["fingerprint"] != args.expect:
        raise KnowledgeError("块指纹与上次确认的版本不同，请核对差异。")
    # SiYuan updateBlock offers type locking, not atomic compare-and-swap.
    if api.read(target)["fingerprint"] != args.expect:
        raise KnowledgeError("检查期间目标发生变化，已停止更新。")
    return write_once(api, parent, args.key, body, target)


def load_note(path: Path) -> str:
    path = path.resolve()
    if path.suffix.casefold() == ".sy" or not path.is_file():
        raise KnowledgeError("请选择独立的 UTF-8 正文文件，思源内部块请用 read 按 ID 获取。")
    with path.open("rb") as stream:
        raw = stream.read(MAX_NOTE + 1)
    if len(raw) > MAX_NOTE:
        raise KnowledgeError("单个条目超过 256 KiB，请按知识主题拆分。")
    body = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
    if not body.strip() or "\0" in body:
        raise KnowledgeError("条目正文为空或包含无效字符。")
    return body


def execute(args: argparse.Namespace) -> dict:
    address = local_address(args.url)
    if args.command == "demo":
        return {
            "status": "preview",
            "offline": True,
            "example": make_source(
                "20260101000000-a123456", "example", "离线示例：先核对作业编号，再读取结果。"
            ),
        }
    if args.command == "search":
        return SiYuan(address).search(args.query, args.limit, args.parent)
    check_id(args.block_id)
    if args.command == "read":
        record = SiYuan(address).read(args.block_id)
        managed = inspect_managed(record)
        return {"status": "read", "managed": bool(managed), **record}
    if not KEY.fullmatch(args.key):
        raise KnowledgeError(
            "条目标识限 1–80 个英文字母、数字、点、下划线或连字符，以字母或数字开头。"
        )
    if args.command == "update" and not DIGEST.fullmatch(args.expect):
        raise KnowledgeError("请提供上次确认的 64 位小写 SHA-256 指纹。")
    body = load_note(args.file)
    if not args.apply:
        plan = {
            "status": "preview",
            "offline": True,
            "action": args.command,
            "key": args.key,
            "body": body,
        }
        if args.command == "create":
            plan["parent_id"] = args.block_id
        else:
            plan.update(id=args.block_id, expect=args.expect)
        return plan

    # Serialize CLI writers sharing this temporary directory. The empty SQLite
    # file provides an OS-released lock and never holds notebook data or tokens.
    lock = Path(tempfile.gettempdir()) / "axiomworks-siyuan-writer.sqlite3"
    with closing(sqlite3.connect(lock, timeout=8)) as mutex:
        mutex.execute("BEGIN IMMEDIATE")
        return reconcile(SiYuan(address), args, body)


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--url", default=DEFAULT_URL, help="本地思源 HTTP 地址，默认 %(default)s")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="离线生成示例")
    read = commands.add_parser("read", help="按块 ID 回读原文和完整指纹")
    read.add_argument("block_id")
    search = commands.add_parser("search", help="按字面内容查询候选块", allow_abbrev=False)
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10, help="结果数，取值 1–100")
    search.add_argument("--parent", help="仅查指定父块的直接子块")
    for name, label in (("create", "追加独立受管块"), ("update", "按指纹更新独立受管块")):
        edit = commands.add_parser(name, help=label, allow_abbrev=False)
        edit.add_argument("block_id", help="父块 ID" if name == "create" else "受管块 ID")
        edit.add_argument("--key", required=True, help="父块下稳定、唯一的条目标识")
        edit.add_argument("--file", required=True, type=Path, help="UTF-8 正文文件")
        if name == "update":
            edit.add_argument("--expect", required=True, help="上次确认的完整指纹")
        edit.add_argument("--apply", action="store_true", help="授权后实际写入，默认离线预览")
    return cli


def main() -> int:
    args = parser().parse_args()
    try:
        output = execute(args)
    except KnowledgeError as exc:
        output = {"error": str(exc)}
    except (OSError, UnicodeError, sqlite3.Error):
        output = {"error": "请检查本地输入文件、UTF-8 编码或临时目录写入锁。"}
    sys.stdout.buffer.write(
        (json.dumps(output, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return 2 if "error" in output else 0


if __name__ == "__main__":
    raise SystemExit(main())
