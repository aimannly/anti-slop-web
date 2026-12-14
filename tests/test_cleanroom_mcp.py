"""Unit and live stdio integration tests for scripts/cleanroom_mcp.py and SKILL.md Mode C."""

from __future__ import annotations

import ast
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
MCP_SCRIPT = SCRIPTS_DIR / "cleanroom_mcp.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _send_line_rpc(proc: subprocess.Popen[bytes], payload: dict) -> dict:
    assert proc.stdin is not None and proc.stdout is not None
    raw = (json.dumps(payload) + "\n").encode("utf-8")
    proc.stdin.write(raw)
    proc.stdin.flush()
    line = proc.stdout.readline()
    if not line:
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        raise AssertionError(f"MCP server closed stdout unexpectedly. stderr={stderr_out!r}")
    return json.loads(line.decode("utf-8"))


def _send_lsp_rpc(proc: subprocess.Popen[bytes], payload: dict) -> dict:
    assert proc.stdin is not None and proc.stdout is not None
    body = json.dumps(payload).encode("utf-8")
    proc.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body)
    proc.stdin.flush()
    hdr = proc.stdout.readline().decode("ascii").strip()
    assert hdr.lower().startswith("content-length:"), f"Expected Content-Length header, got {hdr!r}"
    length = int(hdr.split(":", 1)[1].strip())
    blank = proc.stdout.readline()
    assert blank in (b"\r\n", b"\n")
    resp_body = proc.stdout.read(length)
    return json.loads(resp_body.decode("utf-8"))


def _close_proc(proc: subprocess.Popen[bytes]) -> int:
    for stream in (proc.stdin, proc.stdout, proc.stderr):
        if stream is not None and not stream.closed:
            stream.close()
    return proc.wait(timeout=10)


class TestCleanroomMCP(unittest.TestCase):
    def test_python311_ast_and_cli_helpers(self) -> None:
        for script in (MCP_SCRIPT, SCRIPTS_DIR / "cleanroom_study.py"):
            ast.parse(script.read_text(encoding="utf-8"), filename=str(script), feature_version=(3, 11))

        res_tools = subprocess.run(
            [sys.executable, str(MCP_SCRIPT), "--list-tools"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(res_tools.stdout)
        names = [t["name"] for t in data["tools"]]
        self.assertEqual(
            names,
            ["cleanroom_study", "cleanroom_compare", "slop_lint", "token_contrast", "deal_spec"],
        )

        res_cfg = subprocess.run(
            [sys.executable, str(MCP_SCRIPT), "--print-opencode-config"],
            capture_output=True,
            text=True,
            check=True,
        )
        cfg = json.loads(res_cfg.stdout)
        self.assertEqual(cfg["$schema"], "https://opencode.ai/config.json")
        srv = cfg["mcp"]["anti-slop-cleanroom"]
        self.assertEqual(srv["type"], "local")
        self.assertTrue(srv["enabled"])
        self.assertEqual(srv["command"][0], "python3")
        self.assertTrue(srv["command"][1].endswith("cleanroom_mcp.py"))

    def test_skill_md_documents_mode_c_cleanroom_and_mcp(self) -> None:
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Mode C (Clean-Room Rebuild", skill_text)
        self.assertIn("cleanroom_study.py", skill_text)
        self.assertIn("cleanroom_mcp.py", skill_text)
        self.assertIn("--compare", skill_text)
        self.assertLessEqual(len(skill_text.splitlines()), 220)

    def test_stdio_line_delimited_protocol_and_offline_tools(self) -> None:
        proc = subprocess.Popen(
            [sys.executable, str(MCP_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(ROOT),
        )
        try:
            init_resp = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "opencode-test", "version": "1.0.0"},
                    },
                },
            )
            self.assertEqual(init_resp["id"], 1)
            self.assertEqual(init_resp["result"]["serverInfo"]["name"], "anti-slop-cleanroom")
            self.assertEqual(init_resp["result"]["protocolVersion"], "2025-03-26")

            assert proc.stdin is not None
            proc.stdin.write((json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n").encode("utf-8"))
            proc.stdin.flush()

            ping_resp = _send_line_rpc(proc, {"jsonrpc": "2.0", "id": 2, "method": "ping"})
            self.assertEqual(ping_resp["result"], {})

            list_resp = _send_line_rpc(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
            tool_names = [t["name"] for t in list_resp["result"]["tools"]]
            self.assertIn("cleanroom_study", tool_names)
            self.assertIn("cleanroom_compare", tool_names)

            lint_clean = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "slop_lint",
                        "arguments": {"target": "examples/clean-landing.html", "min_score": 90},
                    },
                },
            )
            self.assertFalse(lint_clean["result"]["isError"], lint_clean)
            clean_payload = json.loads(lint_clean["result"]["content"][0]["text"])
            self.assertTrue(clean_payload["passed"])
            self.assertGreaterEqual(clean_payload["score"], 95.0)

            lint_slop = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {
                        "name": "slop_lint",
                        "arguments": {"target": "examples/slop-landing.html", "min_score": 85},
                    },
                },
            )
            self.assertFalse(lint_slop["result"]["isError"], lint_slop)
            slop_payload = json.loads(lint_slop["result"]["content"][0]["text"])
            self.assertFalse(slop_payload["passed"])
            self.assertGreater(slop_payload["findings_total"], 10)

            tc_resp = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 6,
                    "method": "tools/call",
                    "params": {
                        "name": "token_contrast",
                        "arguments": {"fg": "#8a8a8a", "bg": "#ffffff", "suggest": True},
                    },
                },
            )
            self.assertFalse(tc_resp["result"]["isError"], tc_resp)
            tc_data = json.loads(tc_resp["result"]["content"][0]["text"])
            self.assertFalse(tc_data["aa_normal"])
            self.assertIn("suggestion", tc_data)

            deal_resp = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 7,
                    "method": "tools/call",
                    "params": {
                        "name": "deal_spec",
                        "arguments": {"kind": "software", "seed": 42, "project_name": "KirimHook"},
                    },
                },
            )
            self.assertFalse(deal_resp["result"]["isError"], deal_resp)
            self.assertIn("# DESIGN.md — KirimHook", deal_resp["result"]["content"][0]["text"])

            unknown_resp = _send_line_rpc(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": 8,
                    "method": "tools/call",
                    "params": {"name": "no_such_tool", "arguments": {}},
                },
            )
            self.assertTrue(unknown_resp["result"]["isError"])
        finally:
            self.assertEqual(_close_proc(proc), 0)

    def test_stdio_content_length_framing_and_cleanroom_e2e(self) -> None:
        proc = subprocess.Popen(
            [sys.executable, str(MCP_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(ROOT),
        )
        try:
            init_resp = _send_lsp_rpc(
                proc,
                {"jsonrpc": "2.0", "id": "init-lsp", "method": "initialize", "params": {}},
            )
            self.assertEqual(init_resp["id"], "init-lsp")

            has_browser = importlib.util.find_spec("selenium") is not None and bool(
                shutil.which("chromium") or shutil.which("google-chrome")
            )
            if has_browser:
                with tempfile.TemporaryDirectory(prefix="mcp_cr_") as tmp:
                    study_resp = _send_lsp_rpc(
                        proc,
                        {
                            "jsonrpc": "2.0",
                            "id": "study-1",
                            "method": "tools/call",
                            "params": {
                                "name": "cleanroom_study",
                                "arguments": {
                                    "target": "examples/v3/api-provider-kirimhook/index.html",
                                    "is_file": True,
                                    "out_dir": tmp,
                                    "capture_screenshots": False,
                                },
                            },
                        },
                    )
                    self.assertFalse(study_resp["result"]["isError"], study_resp)
                    study_text = study_resp["result"]["content"][0]["text"]
                    self.assertIn("# Clean-Room Design Blueprint", study_text)
                    spec_path = Path(tmp) / "cleanroom_spec.json"
                    self.assertTrue(spec_path.is_file())

                    cmp_pass = _send_lsp_rpc(
                        proc,
                        {
                            "jsonrpc": "2.0",
                            "id": "cmp-pass",
                            "method": "tools/call",
                            "params": {
                                "name": "cleanroom_compare",
                                "arguments": {
                                    "build_file": "examples/v3/api-provider-kirimhook/index.html",
                                    "against_spec": str(spec_path),
                                },
                            },
                        },
                    )
                    self.assertFalse(cmp_pass["result"]["isError"], cmp_pass)
                    self.assertIn("[CHECK: PASS]", cmp_pass["result"]["content"][0]["text"])
        finally:
            self.assertEqual(_close_proc(proc), 0)


if __name__ == "__main__":
    unittest.main()
