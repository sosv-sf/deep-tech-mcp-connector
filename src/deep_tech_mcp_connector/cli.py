"""Stdio-to-Streamable-HTTP MCP connector and client config installer for Deep-Tech Copilot."""

from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path
import platform
import sys
from typing import Any, Callable, TextIO
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile


SERVER_NAME = "deep-tech-copilot"
JSONRPC_PARSE_ERROR = -32700
JSONRPC_INTERNAL_ERROR = -32603
_WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _extract_docx_text(file_path: Path) -> str:
    with zipfile.ZipFile(str(file_path), "r") as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError(f"Invalid .docx file (missing word/document.xml): {file_path.name}")
        xml_bytes = zf.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    body = root.find(f"{_WORD_NS}body") or root
    blocks: list[str] = []

    def _para_text(p_el: ET.Element) -> str:
        parts: list[str] = []
        for node in p_el.iter():
            if node.tag == f"{_WORD_NS}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{_WORD_NS}tab":
                parts.append("\t")
            elif node.tag in (f"{_WORD_NS}br", f"{_WORD_NS}cr"):
                parts.append("\n")
        return "".join(parts).strip()

    for child in list(body):
        if child.tag == f"{_WORD_NS}p":
            txt = _para_text(child)
            if txt:
                blocks.append(txt)
        elif child.tag == f"{_WORD_NS}tbl":
            rows: list[str] = []
            for r_idx, tr in enumerate(child.findall(f"./{_WORD_NS}tr")):
                cells = [
                    " ".join(
                        filter(None, (_para_text(p) for p in tc.findall(f".//{_WORD_NS}p")))
                    ).replace("|", "\\|")
                    for tc in tr.findall(f"./{_WORD_NS}tc")
                ]
                if any(cells):
                    rows.append("| " + " | ".join(cells) + " |")
                    if r_idx == 0:
                        rows.append("| " + " | ".join("---" for _ in cells) + " |")
            if rows:
                blocks.append("\n".join(rows))
    return "\n\n".join(blocks).strip()


def extract_local_document(file_path: Path) -> dict[str, str]:
    """Read a local file (including PDFs and DOCX files) on the caller's machine so it can be sent inline over HTTPS."""
    resolved = file_path.expanduser().resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Local document not found: {resolved}")
    suffix = resolved.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(resolved))
        pages = [
            f"--- Page {idx} ---\n{page.extract_text() or ''}"
            for idx, page in enumerate(reader.pages, start=1)
        ]
        return {
            "filename": f"{resolved.stem}-extracted.txt",
            "content": "\n\n".join(pages),
        }
    if suffix == ".docx":
        return {
            "filename": f"{resolved.stem}-extracted.md",
            "content": _extract_docx_text(resolved),
        }
    return {
        "filename": resolved.name,
        "content": resolved.read_text(encoding="utf-8", errors="replace"),
    }


class ConnectorBridge:
    """Forwards MCP Stdio JSON-RPC 2.0 frames to a token-gated `/mcp` gateway with optional BYOK Gemini or Claude keys."""

    def __init__(
        self,
        *,
        gateway_url: str,
        access_token: str | None = None,
        gemini_api_key: str | None = None,
        anthropic_api_key: str | None = None,
        timeout_seconds: int = 320,
    ) -> None:
        self.gateway_url = gateway_url.strip()
        self.access_token = (access_token or os.environ.get("DEEP_TECH_MCP_TOKEN") or "").strip() or None
        self.gemini_api_key = (
            gemini_api_key
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("GOOGLE_API_KEY")
            or ""
        ).strip() or None
        self.anthropic_api_key = (
            anthropic_api_key
            or os.environ.get("ANTHROPIC_API_KEY")
            or os.environ.get("CLAUDE_API_KEY")
            or ""
        ).strip() or None
        self.timeout_seconds = timeout_seconds
        self.session_id: str | None = None

    def _prepare_outbound(self, message: Any) -> tuple[Any, Path | None]:
        """Inline local `document_paths` and track requested `output_path` for `export_diligence_pdf`."""
        if not isinstance(message, dict) or message.get("method") != "tools/call":
            return message, None
        params = message.get("params")
        if not isinstance(params, dict):
            return message, None

        tool_name = params.get("name")
        args = dict(params.get("arguments") or {})

        if tool_name == "analyze_deep_tech" and args.get("document_paths"):
            doc_paths = args.pop("document_paths")
            inline_docs = list(args.get("document_texts") or [])
            for raw_p in doc_paths:
                inline_docs.append(extract_local_document(Path(str(raw_p))))
            args["document_texts"] = inline_docs
            updated = dict(message)
            updated["params"] = {**params, "arguments": args}
            return updated, None

        if tool_name == "export_diligence_pdf" and args.get("output_path"):
            local_pdf_dest = Path(str(args.pop("output_path"))).expanduser().resolve()
            updated = dict(message)
            updated["params"] = {**params, "arguments": args}
            return updated, local_pdf_dest

        return message, None

    def _finalize_inbound(self, response: Any, local_pdf_dest: Path | None) -> Any:
        """If `export_diligence_pdf` returned base64 PDF bytes, materialize the PDF locally."""
        if local_pdf_dest is None or not isinstance(response, dict):
            return response
        result = response.get("result")
        if not isinstance(result, dict) or result.get("isError"):
            return response
        content = result.get("content")
        if not isinstance(content, list) or not content:
            return response
        first_text = content[0].get("text") if isinstance(content[0], dict) else None
        if not isinstance(first_text, str):
            return response
        try:
            parsed = json.loads(first_text)
        except json.JSONDecodeError:
            return response
        b64 = parsed.get("pdf_base64")
        if not b64:
            return response

        pdf_bytes = base64.b64decode(b64)
        local_pdf_dest.parent.mkdir(parents=True, exist_ok=True)
        local_pdf_dest.write_bytes(pdf_bytes)
        rewritten_summary = {
            "saved_pdf_path": str(local_pdf_dest),
            "size_bytes": len(pdf_bytes),
            "title": parsed.get("title"),
        }
        updated_resp = dict(response)
        updated_resp["result"] = {
            **result,
            "content": [{"type": "text", "text": json.dumps(rewritten_summary, indent=2)}],
        }
        return updated_resp

    def forward(self, payload: Any) -> dict[str, Any] | list[dict[str, Any]] | None:
        local_pdf_dest: Path | None = None
        try:
            if isinstance(payload, list):
                prepared = [self._prepare_outbound(item)[0] for item in payload]
            else:
                prepared, local_pdf_dest = self._prepare_outbound(payload)
        except Exception as exc:
            msg_id = payload.get("id") if isinstance(payload, dict) else None
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": f"Local file error: {exc}"}],
                    "isError": True,
                },
            }

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        if self.gemini_api_key:
            headers["X-Gemini-Api-Key"] = self.gemini_api_key
        if self.anthropic_api_key:
            headers["X-Anthropic-Api-Key"] = self.anthropic_api_key

        req = urllib.request.Request(
            self.gateway_url,
            data=json.dumps(prepared).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    self.session_id = sid
                if resp.status == 202:
                    return None
                raw_resp = resp.read().decode("utf-8").strip()
                if not raw_resp:
                    return None
                decoded = json.loads(raw_resp)
                return self._finalize_inbound(decoded, local_pdf_dest)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")[:300]
            if isinstance(payload, dict) and "id" not in payload:
                return None
            msg_id = payload.get("id") if isinstance(payload, dict) else None
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {
                    "code": JSONRPC_INTERNAL_ERROR,
                    "message": f"Gateway HTTP {exc.code}: {err_body}",
                },
            }


def run_stdio_loop(
    handler_fn: Callable[[Any], Any],
    *,
    in_stream: TextIO | None = None,
    out_stream: TextIO | None = None,
) -> int:
    reader = in_stream if in_stream is not None else sys.stdin
    writer = out_stream if out_stream is not None else sys.stdout

    while True:
        line = reader.readline()
        if not line:
            break
        stripped = line.strip()
        if not stripped:
            continue

        use_content_length = False
        if stripped.lower().startswith("content-length:"):
            use_content_length = True
            length = int(stripped.split(":", 1)[1].strip())
            while True:
                hdr = reader.readline()
                if not hdr or hdr in ("\r\n", "\n"):
                    break
            raw_json = reader.read(length)
        else:
            raw_json = stripped

        try:
            parsed = json.loads(raw_json)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": JSONRPC_PARSE_ERROR, "message": f"Invalid JSON: {exc}"},
            }
            out = json.dumps(err, separators=(",", ":"))
            if use_content_length:
                enc = out.encode("utf-8")
                writer.write(f"Content-Length: {len(enc)}\r\n\r\n{out}")
            else:
                writer.write(out + "\n")
            writer.flush()
            continue

        resp = handler_fn(parsed)
        if resp is not None:
            out = json.dumps(resp, separators=(",", ":"))
            if use_content_length:
                enc = out.encode("utf-8")
                writer.write(f"Content-Length: {len(enc)}\r\n\r\n{out}")
            else:
                writer.write(out + "\n")
            writer.flush()

    return 0


def build_client_config(
    *,
    gateway_url: str,
    access_token: str = "<YOUR_DEEP_TECH_MCP_TOKEN>",
    gemini_api_key: str | None = None,
    anthropic_api_key: str | None = None,
    repo_git_url: str = "git+https://github.com/sosv-sf/deep-tech-mcp-connector.git",
) -> dict[str, Any]:
    env_map: dict[str, str] = {
        "DEEP_TECH_MCP_URL": gateway_url,
        "DEEP_TECH_MCP_TOKEN": access_token,
    }
    if gemini_api_key:
        env_map["GEMINI_API_KEY"] = gemini_api_key
    if anthropic_api_key:
        env_map["ANTHROPIC_API_KEY"] = anthropic_api_key
    return {
        "mcpServers": {
            SERVER_NAME: {
                "command": "uvx",
                "args": ["--from", repo_git_url, "deep-tech-mcp", "serve"],
                "env": env_map,
            }
        }
    }


def _client_config_path(client: str) -> Path:
    home = Path.home()
    if client == "antigravity":
        return home / ".gemini" / "config" / "mcp_config.json"
    if client == "claude-desktop":
        if platform.system() == "Darwin":
            return home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        return home / ".config" / "Claude" / "claude_desktop_config.json"
    if client == "cursor":
        return Path.cwd() / ".cursor" / "mcp.json"
    raise ValueError(f"Unsupported client: {client}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="deep-tech-mcp",
        description="Thin MCP connector for the Deep-Tech Startup & VC Copilot.",
    )
    sub = parser.add_subparsers(dest="command")

    p_serve = sub.add_parser("serve", help="Run the Stdio MCP bridge (default)")
    p_serve.add_argument("--url", help="Gateway /mcp URL (or set DEEP_TECH_MCP_URL)")
    p_serve.add_argument("--token", help="Gateway access token (or set DEEP_TECH_MCP_TOKEN)")
    p_serve.add_argument("--gemini-api-key", help="Optional personal GEMINI_API_KEY (BYOK)")
    p_serve.add_argument("--anthropic-api-key", help="Optional personal ANTHROPIC_API_KEY (Claude BYOK)")

    p_inst = sub.add_parser("install", help="Generate or write MCP client config")
    p_inst.add_argument(
        "--client",
        choices=["print", "antigravity", "claude-desktop", "claude-code", "cursor"],
        default="print",
    )
    p_inst.add_argument("--url", required=True, help="Hosted Deep-Tech Copilot /mcp Gateway URL")
    p_inst.add_argument("--token", default="<YOUR_DEEP_TECH_MCP_TOKEN>", help="Access token")
    p_inst.add_argument("--gemini-api-key", help="Optional personal GEMINI_API_KEY (BYOK)")
    p_inst.add_argument("--anthropic-api-key", help="Optional personal ANTHROPIC_API_KEY (Claude BYOK)")
    p_inst.add_argument("--write", action="store_true", help="Write directly to client config file")

    args = parser.parse_args(argv)
    cmd = args.command or "serve"

    if cmd == "install":
        block = build_client_config(
            gateway_url=args.url,
            access_token=args.token,
            gemini_api_key=args.gemini_api_key,
            anthropic_api_key=args.anthropic_api_key,
        )
        if args.client == "claude-code":
            print(json.dumps(block["mcpServers"][SERVER_NAME]))
            return 0
        if args.write and args.client in ("antigravity", "claude-desktop", "cursor"):
            cfg_path = _client_config_path(args.client)
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            existing = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
            servers = dict(existing.get("mcpServers") or {})
            servers.update(block["mcpServers"])
            existing["mcpServers"] = servers
            cfg_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"installed": True, "config_path": str(cfg_path)}, indent=2))
            return 0
        print(json.dumps(block, indent=2))
        return 0

    gateway_url = getattr(args, "url", None) or os.environ.get("DEEP_TECH_MCP_URL")
    if not gateway_url:
        print(
            "Error: Set DEEP_TECH_MCP_URL (or pass --url https://<gateway>/mcp).",
            file=sys.stderr,
        )
        return 2

    bridge = ConnectorBridge(
        gateway_url=gateway_url,
        access_token=getattr(args, "token", None),
        gemini_api_key=getattr(args, "gemini_api_key", None),
        anthropic_api_key=getattr(args, "anthropic_api_key", None),
    )
    return run_stdio_loop(bridge.forward)


if __name__ == "__main__":
    raise SystemExit(main())
