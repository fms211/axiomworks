"""Check the actual Codex client with local read-only plugin and skills discovery RPCs."""

from __future__ import annotations

import argparse
import json
import queue
import shutil
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / ".agents/plugins/marketplace.json"


def check(codex, sandbox):
    client = subprocess.Popen(
        [codex, "app-server"],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        encoding="utf-8",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    replies = queue.Queue()

    def read_replies():
        try:
            for line in client.stdout:
                replies.put(json.loads(line))
        finally:
            replies.put(None)

    def request(key, method, params):
        msg = {"method": method, "params": params}
        if key is not None:
            msg["id"] = key
        client.stdin.write(json.dumps(msg) + "\n")
        client.stdin.flush()
        if key is None:
            return
        while True:
            reply = replies.get(timeout=25)
            if reply is None:
                raise RuntimeError("App server closed before discovery finished")
            if reply.get("id") == key:
                if "error" in reply:
                    raise RuntimeError(f"{method} failed: {reply['error'].get('message', '')}")
                return reply["result"]

    reader = threading.Thread(target=read_replies, daemon=True)
    reader.start()
    try:
        request(
            1,
            "initialize",
            {
                "clientInfo": {
                    "name": "aw_local_catalog_check",
                    "title": "AxiomWorks",
                    "version": "1.0.0",
                },
                "capabilities": {"experimentalApi": True},
            },
        )
        request(None, "initialized", {})
        package = request(
            2, "plugin/read", {"marketplacePath": str(CATALOG), "pluginName": "axiomworks"}
        )["plugin"]
        catalog = request(3, "plugin/list", {"cwds": [str(ROOT)], "marketplaceKinds": ["local"]})
        found = any(m.get("name") == "axiomworks-local" for m in catalog.get("marketplaces", []))
        names = {s["name"].removeprefix("axiomworks:") for s in package["skills"]}
        expected = {p.parent.name for p in (ROOT / "plugins/axiomworks/skills").glob("*/SKILL.md")}
        if not found or len(names) != 19 or expected != names:
            raise ValueError(
                f"Unexpected discovery results. Marketplace={found}, missing={sorted(expected - names)}"
            )
        result = {
            "marketplace": package["marketplaceName"],
            "plugin": package["summary"]["name"],
            "version": package["summary"].get("localVersion"),
            "discovered": len(names),
        }
        if sandbox:
            folder = (sandbox / ".agents/skills").resolve()
            data = request(
                4, "skills/list", {"cwds": [str(sandbox.resolve())], "forceReload": True}
            )["data"]
            active = {
                s["name"]
                for d in data
                for s in d["skills"]
                if s["enabled"] and Path(s["path"]).resolve().is_relative_to(folder)
            }
            if names - active:
                raise ValueError(f"Missing local skills under target: {sorted(names - active)}")
            result["enabled_in_selected_directory"] = len(names & active)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        client.stdin.close()
        try:
            client.wait(timeout=5)
        except subprocess.TimeoutExpired:
            client.terminate()
            client.wait(timeout=5)
        reader.join(timeout=1)
        client.stdout.close()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", default=shutil.which("codex.exe") or shutil.which("codex"))
    parser.add_argument(
        "--home", type=Path, help="Also verify an independently installed profile in DIR"
    )
    config = parser.parse_args()
    if not config.codex:
        parser.error("Supply --codex PATH to a client with app-server support")
    try:
        check(config.codex, config.home)
    except (KeyError, ValueError, OSError, RuntimeError, queue.Empty) as error:
        parser.error(str(error) or "No response within 25 seconds")
