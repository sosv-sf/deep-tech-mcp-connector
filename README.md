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

## 3. Everyday Diligence Example Prompts (Once connected)



### 3.1 Example Risk Audit 
```text
Use the `deep-tech-copilot` MCP server (`analyze_deep_tech`) to help us audit the risk of our startup. We are a pre-seed precision-fermentation startup making a specialty lipid at 1.8 g/L in 2L bench bioreactors (commercial target: 12 g/L at 10,000L for $18/kg COGS). We have $420k cash, $60k/month burn, two co-founders (strain engineer + bioprocess PhD, no commercial lead), and two non-binding cosmetic sample requests. Run a PT-squared and M-to-the-fourth risk audit, map kill chains, and design the fastest, most frugal experiments that buy decisive Seed proof before cash runs out.
```

### 3.2 Example Venture Outcome Audits 
```text
Use the `deep-tech-copilot` MCP server (`analyze_deep_tech`) to help us model the scale of our startup. Analyze the attached deck for information. We are a pre-seed precision-fermentation startup making a specialty lipid at 1.8 g/L in 2L bench bioreactors (commercial target: 12 g/L at 10,000L for $18/kg COGS). We have $420k cash, $60k/month burn, two co-founders (strain engineer + bioprocess PhD, no commercial lead), and two non-binding cosmetic sample requests. Run a PT-squared and M-to-the-fourth risk audit, map kill chains, and design the fastest, most frugal experiments that buy decisive Seed proof before cash runs out.
```

### 3.3 Example BD Outcome Audits 
```text
An innovation scout at a Fortune 500 agrochemical company offered their logo on our website if we run an unpaid 12-month global-exclusive field trial on our bio-fungicide. Our monthly burn is $85k with $510k cash on hand, and batch formulation for their trial costs $110k. Map buyer roles vs. real budget authority, build a want/give/get table, qualify the buying process, and propose a fast, paid, non-exclusive pilot scope that protects our upside and runway.
```

### 3.4 Example Partner Deck Recommendations
```text
Convert our investor pitch into a 10-slide strategic-partner deck for the VP of R&D and Head of Manufacturing at a Tier-1 EV battery cell maker. We have validated a dry-coated silicon-anode binder in 5 Ah pouch cells (420 cycles at 80% retention, 3rd-party lab verified) using roll-to-roll tolling—without disclosing our proprietary polymer crosslinker recipe. Specify slide-by-slide claims, required proof, capability/production framing, and strict IP disclosure boundaries.
```

### 3.5 Failure-mode Red-Teaming
```text
Run a red-team failure-mode audit on our Seed-stage enzyme discovery startup. We raised $4M 14 months ago ($1.3M cash left, $150k/month burn), built an 11-person wet-lab + ML platform screening 4 industrial verticals at once, have 1 academic paper in review, zero paid customer contracts, and rely on a single Fortune 100 JDA negotiation that has dragged on for 8 months. Diagnose science-first, value-capture, partner-dependence, and zombie risks, and set immediate stop-loss gates and frugal corrective actions.
```

### 3.7 Fundraising
```text
Triage our $3.5M Seed round pipeline and survival runway. We have $380k cash in the bank at $95k/month burn. Our tracker currently counts '$2.9M raised': $250k wired SAFE cash, $300k signed SAFE awaiting wire next week, $1.1M conditional on landing a lead priced-round term sheet, and $1.25M in friendly verbal 'soft circles' from non-lead funds. Separate real vs. unverified commitments, expose the runway gap, and give a week-by-week action plan to force a clean close.
```








