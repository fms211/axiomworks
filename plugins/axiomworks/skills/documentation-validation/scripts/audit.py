"""Audit a built HTML tree entirely offline and emit an AxiomWorks review report."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


@dataclass(frozen=True)
class Reference:
    tag: str
    url: str
    kind: str
    line: int


@dataclass
class Page:
    path: str
    ids: dict[str, int] = field(default_factory=dict)
    names: set[str] = field(default_factory=set)
    h1: list[int] = field(default_factory=list)
    main_h1: list[int] = field(default_factory=list)
    main_line: int | None = None
    references: list[Reference] = field(default_factory=list)
    base: Reference | None = None


def srcset_urls(value: str):
    # The URL may itself contain commas, e.g. data:image/png;base64,... .
    remaining = value.lstrip(" ,\t\r\n")
    while remaining:
        parts = remaining.split(maxsplit=1)
        yield parts[0].rstrip(",")
        remaining = parts[1] if len(parts) == 2 else ""
        if not parts[0].endswith(","):
            remaining = remaining.partition(",")[2]
        remaining = remaining.lstrip(" ,\t\r\n")


class Findings:
    def __init__(self):
        self.issues = []
        self.occurrences = {}

    def add(
        self,
        page: Page,
        line: int,
        rule: str,
        severity: str,
        dimension: str,
        title: str,
        original: str,
        problem: str,
        evidence: str,
        suggestion: str,
        retest: str,
    ):
        # Keep the ID stable through line shifts in otherwise identical markup.
        identity = json.dumps([page.path, rule, original], ensure_ascii=False)
        self.occurrences[identity] = self.occurrences.get(identity, 0) + 1
        key = f"{identity}:{self.occurrences[identity]}"
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
        self.issues.append(
            {
                "id": f"HTML-{digest}",
                "rule": rule,
                "severity": severity,
                "dimension": dimension,
                "title": title,
                "path": page.path,
                "line": line,
                "original": original,
                "problem": problem,
                "evidence": evidence,
                "suggestion": suggestion,
                "retest": retest,
                "feedback": [],
            }
        )


class PageReader(HTMLParser):
    def __init__(self, page: Page, findings: Findings):
        super().__init__(convert_charrefs=True)
        self.page = page
        self.findings = findings
        self.templates = 0
        self.main_depth = 0
        self.head_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.templates += 1
        if self.templates:
            return
        line = self.getpos()[0]
        attributes = {k: v or "" for k, v in attrs}
        page = self.page
        if tag == "head":
            self.head_depth += 1
        if tag == "main":
            self.main_depth += 1
            page.main_line = page.main_line or line
        if tag == "h1" and not self.head_depth:
            page.h1.append(line)
            if self.main_depth:
                page.main_h1.append(line)

        if "id" in attributes:
            value = attributes["id"]
            if not value or re.search(r"[\t\n\f\r ]", value):
                self.findings.add(
                    page,
                    line,
                    "invalid-id",
                    "P2",
                    "Q06",
                    "锚点标识格式无效",
                    f'id="{value}"',
                    "浏览器或构建工具可能无法定位目标。",
                    "id 为空或含空白字符。",
                    "使用唯一且无空白的 id，并更新引用。",
                    "重新构建后检查该锚点。",
                )
            elif value in page.ids:
                self.findings.add(
                    page,
                    line,
                    "duplicate-id",
                    "P2",
                    "Q06",
                    "页面存在重复 ID",
                    f'id="{value}"',
                    "同一锚点可能定位到错误的段落。",
                    f"第 {page.ids[value]} 行和第 {line} 行共用这个 id。",
                    "为重复元素设置独立的 id，并同步更新引用。",
                    "重建后逐一打开相关链接，确认跳转到指定段落。",
                )
            else:
                page.ids[value] = line
        if tag == "a" and attributes.get("name"):
            page.names.add(attributes["name"])

        def reference(key, kind):
            if key in attributes:
                page.references.append(Reference(tag, attributes[key], kind, line))

        if tag == "base" and page.base is None and "href" in attributes:
            page.base = Reference(tag, attributes["href"], "links", line)
        if tag in ("a", "area"):
            reference("href", "links")
        if tag in ("img", "source"):
            if tag == "img" and not (
                attributes.get("src", "").strip() or attributes.get("srcset", "").strip()
            ):
                self.findings.add(
                    page,
                    line,
                    "missing-src",
                    "P2",
                    "Q08",
                    "图片缺少地址",
                    "<img>",
                    "正文图片无法加载。",
                    "未找到有效的 src 或 srcset。",
                    "补充图片地址并确认资源随构建产物发布。",
                    "重建后检查图片展示。",
                )
            elif attributes.get("src"):
                reference("src", "images" if tag == "img" else "assets")
            for url in srcset_urls(attributes.get("srcset", "")):
                page.references.append(Reference(tag, url, "images", line))
        if tag == "video":
            reference("poster", "images")
        if tag in ("audio", "video", "script", "iframe", "track", "embed"):
            reference("src", "assets")
        if tag == "link":
            rel = set(attributes.get("rel", "").lower().split())
            if rel.intersection({"stylesheet", "icon", "modulepreload", "preload"}):
                reference("href", "assets")

    def handle_endtag(self, tag):
        if tag == "template":
            self.templates = max(0, self.templates - 1)
        elif not self.templates:
            if tag == "main":
                self.main_depth = max(0, self.main_depth - 1)
            if tag == "head":
                self.head_depth = max(0, self.head_depth - 1)

    def check_heading(self):
        page = self.page
        headings = page.main_h1 if page.main_line else page.h1
        if len(headings) != 1:
            line = headings[1] if headings else page.main_line or 1
            scope = "main" if page.main_line else "正文"
            self.findings.add(
                page,
                line,
                "single-h1",
                "P2",
                "Q06",
                "正文需要一个一级标题",
                "<h1>" if headings else "",
                "读者难以通过标题定位当前页面的主题。",
                f"{scope} 中有 {len(headings)} 个 H1。",
                "保留一个描述页面主题的 H1，按层级安排其余标题。",
                "重新构建，确认正文只包含一个 H1。",
            )


def decode(value: str) -> str:
    if re.search(r"%(?![a-fA-F0-9]{2})", value):
        raise ValueError("URL 含无效的百分号编码")
    try:
        value = unquote(value, errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("URL 应使用 UTF-8 编码") from exc
    if re.search(r"[\x00-\x1f\x7f]", value):
        raise ValueError("URL 含控制字符")
    return value


def parse_base(value: str) -> tuple[str, ...]:
    if not value.startswith("/") or value.startswith("//") or "?" in value or "#" in value:
        raise ValueError("--base 应为站内绝对路径，例如 /docs/")
    path = decode(value)
    parts = tuple(segment for segment in path.split("/") if segment)
    if "\\" in path or ":" in path or any(part in (".", "..") for part in parts):
        raise ValueError("--base 含无效路径段")
    return parts


def local_target(url: str, source: str | None, base: tuple[str, ...]) -> tuple[str, str] | None:
    """Resolve a URL to a manifest key. Never open a path supplied by page markup."""
    url = url.strip()
    try:
        parts = urlsplit(url)
    except ValueError as exc:
        raise ValueError("URL 格式无效") from exc
    if parts.scheme in {"file", "javascript", "vbscript"}:
        raise ValueError("该地址使用本地文件或脚本协议，无法作为站内目标验证")
    if parts.scheme or parts.netloc or url.startswith("//") or source is None:
        return None
    path = decode(parts.path)
    fragment = decode(parts.fragment.split(":~:text=", 1)[0])
    if not path:
        return source, fragment
    if "\\" in path or ":" in path or path.startswith("//"):
        raise ValueError("URL 含无效路径段")
    segments = path.split("/")
    if path.startswith("/"):
        root_parts = [part for part in segments if part and part != "."]
        if tuple(root_parts[: len(base)]) != base:
            raise ValueError("根路径链接超出配置的部署路径")
        segments = root_parts[len(base) :]
        stack = []
    else:
        stack = source.split("/")[:-1]
    for segment in segments:
        if segment in ("", "."):
            continue
        if segment == "..":
            if not stack:
                raise ValueError("相对链接超出站点根目录")
            stack.pop()
        else:
            stack.append(segment)
    target = "/".join(stack)
    if target and path.split("/")[-1] in ("", ".", ".."):
        target += "/"
    return target, fragment


def match_target(target: str, files: set[str]) -> str | None:
    if target in files:
        return target
    folder = target.rstrip("/")
    prefix = folder + "/" if folder else ""
    candidates = [prefix + "index.html", prefix + "index.htm"]
    if target and not target.endswith("/") and not Path(target).suffix:
        candidates.append(folder + ".html")
    return next((candidate for candidate in candidates if candidate in files), None)


def public_reference(raw: str) -> str:
    """Keep fragment-only anchors while discarding query data, userinfo and URL payloads."""
    visible = raw.strip().partition("?")[0]
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", visible) or visible.startswith("//"):
        return "[external or non-HTTP destination]"
    return visible


def check_references(page, pages, files, base, findings, summary):
    source = page.path
    for ref in ([page.base] if page.base else []) + page.references:
        try:
            resolved = local_target(ref.url, source, base)
        except ValueError as exc:
            findings.add(
                page,
                ref.line,
                "invalid-url",
                "P1",
                "Q06",
                "站内地址无效",
                public_reference(ref.url),
                "发布后的地址可能无法访问。",
                str(exc),
                "按站点部署路径修正地址，确认路径和编码。",
                "重建后从当前页面访问该地址。",
            )
            continue
        if ref.tag == "base":
            source = resolved[0] if resolved else None
            continue
        if resolved is None:
            summary["external"] += 1
            continue
        summary[ref.kind] += 1
        target, fragment = resolved
        key = match_target(target, files)
        if not key or (not ref.url.strip() and ref.kind != "links"):
            kind, severity, dimension = {
                "links": ("链接", "P1", "Q06"),
                "images": ("图片", "P2", "Q08"),
                "assets": ("资源", "P1", "Q12"),
            }[ref.kind]
            findings.add(
                page,
                ref.line,
                "missing-" + ref.kind,
                severity,
                dimension,
                f"{kind}目标不存在",
                public_reference(ref.url),
                f"读者无法访问这个{kind}。",
                f"在构建产物中找不到 {target or '/'}。",
                "核对相对路径、大小写和部署前缀，确认目标文件已加入构建产物。",
                "重新构建并运行审计，打开页面确认目标可访问。",
            )
        elif fragment and key in pages:
            dest = pages[key]
            if (
                fragment.lower() != "top"
                and fragment not in dest.ids
                and fragment not in dest.names
            ):
                findings.add(
                    page,
                    ref.line,
                    "missing-fragment",
                    "P2",
                    "Q06",
                    "链接指向不存在的锚点",
                    public_reference(ref.url),
                    "链接能打开页面，但无法定位指定段落。",
                    f"{key} 中找不到 #{fragment}。",
                    "按构建后的标题 ID 更新链接，或为目标段落添加稳定锚点。",
                    "重新构建并点击该链接，确认页面定位到目标段落。",
                )


def manifest(root: Path) -> dict[str, Path]:
    """Read regular files only. Exclude symlinks, junctions and other reparse points."""
    files = {}

    def raise_error(exc):
        raise exc

    for folder, directories, names in os.walk(root, onerror=raise_error):
        for name in directories[:] + names:
            path = Path(folder) / name
            attributes = path.lstat()
            reparse = (
                getattr(attributes, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            )
            if (
                reparse
                or stat.S_ISLNK(attributes.st_mode)
                or not path.resolve().is_relative_to(root)
            ):
                if name in directories:
                    directories.remove(name)
                continue
            if stat.S_ISREG(attributes.st_mode):
                files[path.relative_to(root).as_posix()] = path
    return files


def audit(root: Path, base: tuple[str, ...], title: str, report_id: str, revision: str) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("SITE_DIR 应为静态站点目录")
    files = manifest(root)
    html_files = sorted(key for key in files if key.lower().endswith((".html", ".htm")))
    if not html_files:
        raise ValueError("目录中未找到 HTML 文件")
    findings = Findings()
    pages = {}
    fingerprint = hashlib.sha256()
    for key in html_files:
        page = pages[key] = Page(key)
        reader = PageReader(page, findings)
        content = files[key].read_bytes()
        fingerprint.update(key.encode("utf-8") + b"\0")
        fingerprint.update(hashlib.sha256(content).digest())
        try:
            reader.feed(content.decode("utf-8-sig"))
            reader.close()
        except UnicodeDecodeError as exc:
            raise ValueError(f"{key} 应使用 UTF-8 编码") from exc
        reader.check_heading()
    summary = {"pages": len(pages), "links": 0, "images": 0, "assets": 0, "external": 0}
    keys = set(files)
    for page in pages.values():
        check_references(page, pages, keys, base, findings, summary)
    findings.issues.sort(key=lambda item: (item["severity"], item["path"], item["line"]))
    summary["issues"] = len(findings.issues)
    fingerprint.update(json.dumps(findings.issues, sort_keys=True).encode("utf-8"))
    prefix = "/" + "/".join(base) + ("/" if base else "")
    dimensions = [
        {
            "id": "Q06",
            "status": "unverified",
            "evidence": f"静态检查覆盖 {summary['pages']} 页和 {summary['links']} 个站内链接。导航体验待人工验证。",
        },
        {
            "id": "Q08",
            "status": "unverified",
            "evidence": f"已检查 {summary['images']} 个站内图片引用。图示内容和实际呈现待验证。",
        },
        {
            "id": "Q12",
            "status": "unverified",
            "evidence": f"已检查 {summary['assets']} 个站内资源引用。部署和跨端表现待验证。",
        },
    ]
    return {
        "schema_version": 1,
        "report_id": report_id,
        "title": title,
        "revision": revision or fingerprint.hexdigest()[:12],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope": f"静态 HTML · 部署路径 {prefix} · {len(pages)} 页 · 仅检查本地构建产物",
        "summary": summary,
        "dimensions": dimensions,
        "issues": findings.issues,
    }


def write_report(data: dict, output: Path | None):
    content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if output is None:
        sys.stdout.buffer.write(content.encode("utf-8"))
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        dir=output.parent, encoding="utf-8", mode="w", newline="\n", delete=False
    )
    try:
        with handle:
            handle.write(content)
        os.replace(handle.name, output)
    finally:
        Path(handle.name).unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, metavar="SITE_DIR")
    parser.add_argument("--base", default="/", help="部署前缀，例如 /docs/")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--title", default="静态站点审计")
    parser.add_argument("--report-id", default="static-html")
    parser.add_argument("--revision", default="")
    args = parser.parse_args()
    try:
        if not args.title.strip() or not args.report_id.strip():
            raise ValueError("--title 和 --report-id 应为非空字符串")
        if args.output:
            if args.output.suffix.lower() != ".json":
                raise ValueError("--output 需要 .json 文件路径")
            if args.output.resolve().is_relative_to(args.site.resolve()):
                raise ValueError("报告应保存到待检站点目录之外，避免改变审计输入。")
        data = audit(
            args.site,
            parse_base(args.base),
            args.title.strip(),
            args.report_id.strip(),
            args.revision.strip(),
        )
        write_report(data, args.output)
        return 1 if data["issues"] else 0
    except (ValueError, OSError, RecursionError) as exc:
        message = exc.strerror if isinstance(exc, OSError) else str(exc)
        sys.stderr.buffer.write(
            (json.dumps({"error": message}, ensure_ascii=False) + "\n").encode("utf-8")
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
