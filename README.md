# Deep-Tech Copilot — MCP Connector (`deep-tech-mcp`)

Lightweight Model Context Protocol (MCP) connector that lets **Antigravity IDE**, **Claude Desktop**, **Claude Code**, **Cursor**, or **Gemini CLI** call the hosted **Deep-Tech Startup & VC Copilot** without installing proprietary skill bundles locally.

## Features
- **Zero-Install `uvx` Launch**: Runs directly via `uvx --from git+https://github.com/sosv-sf/deep-tech-mcp-connector.git deep-tech-mcp serve`.
- **Bring Your Own Key (Gemini OR Claude)**: Pass **either** your own `ANTHROPIC_API_KEY` (`claude-sonnet-4-6`, `claude-opus-4-6`, `claude-haiku-4-5`) **or** your own `GEMINI_API_KEY` (`gemini-4-hydrogen`, `gemini-4-neon`, `gemini-4-carbon`) in `env` to run analyses on your own API quota! If only `ANTHROPIC_API_KEY` is provided, the server automatically switches to `claude-sonnet-4-6`.
- **Local Document & PDF Support**: Automatically extracts text from local pitch decks (`document_paths`) on your machine and saves generated PDF diligence memos (`export_diligence_pdf`) directly to your local disk.

---

## 1. One-Shot Setup Prompt (Paste into your AI coding agent)

Replace `<GATEWAY_URL>`, `<ACCESS_TOKEN>`, and either `ANTHROPIC_API_KEY` or `GEMINI_API_KEY`, then paste into Antigravity, Claude Code, Cursor, or Gemini CLI:

```text
Connect my MCP setup to Deep-Tech Copilot using the public connector `https://github.com/sosv-sf/deep-tech-mcp-connector`. Add an MCP server named `deep-tech-copilot` running `uvx --from git+https://github.com/sosv-sf/deep-tech-mcp-connector.git deep-tech-mcp serve` with env `DEEP_TECH_MCP_URL="<GATEWAY_URL>"`, `DEEP_TECH_MCP_TOKEN="<ACCESS_TOKEN>"`, and my own `ANTHROPIC_API_KEY` (or `GEMINI_API_KEY`). Then verify the connection by calling `list_deep_tech_skills`.
```

---

## 2. Direct `mcp_config.json` (Antigravity / Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "deep-tech-copilot": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/sosv-sf/deep-tech-mcp-connector.git",
        "deep-tech-mcp",
        "serve"
      ],
      "env": {
        "DEEP_TECH_MCP_URL": "https://<YOUR_GATEWAY_HOST>/mcp",
        "DEEP_TECH_MCP_TOKEN": "<YOUR_ACCESS_TOKEN>",
        "ANTHROPIC_API_KEY": "<OPTIONAL_YOUR_CLAUDE_API_KEY>",
        "GEMINI_API_KEY": "<OPTIONAL_YOUR_GEMINI_API_KEY>"
      }
    }
  }
}
```

---

## 3. Everyday Diligence Prompt (Once connected)

```text
Use the `deep-tech-copilot` MCP server (`analyze_deep_tech`) to evaluate this deep-tech company with both Analytical Rigor and Deliberate Risk-Taking. Separate uncompensated commercial/operational traps from high-upside frontier bets worth backing, run `run_venture_finance_check` on any market/runway/exit numbers, and return a decision memo with explicit milestone gates.
```
