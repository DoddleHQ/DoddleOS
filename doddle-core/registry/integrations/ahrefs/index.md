# Ahrefs

> Backlink profile, referring domains and anchors via the **official hosted Ahrefs MCP server**,
> or the public API v3.

## Connection

| Field | Value |
|-------|-------|
| MCP endpoint | `https://api.ahrefs.com/mcp/mcp` (Streamable HTTP) |
| Auth | OAuth consent screen → a dedicated API key tagged `MCP` scope; or a manually generated MCP key |
| Plan | Lite or higher (paid plans start at Lite) |
| Direct API | `https://api.ahrefs.com/v3` with `Authorization: Bearer <API_KEY>` |
| Env | `AHREFS_API_KEY` |

> **Terms:** the external MCP endpoint is for supported AI clients. Calling it from custom
> scripts, bridges, or standalone HTTP/JSON-RPC clients is unsupported and not permitted — use
> the public API for programmatic access.

## Units and limits

Most endpoints consume **API units** with a **50-unit minimum per billable request**. Rank
Tracker, Management and Public endpoints are free. New OAuth-created MCP keys default to
**200,000 units per month** per key; workspace admins can change that in the API keys report.

API v2 is fully deprecated — everything is on v3.

## DoddleOS tool IDs

| Tool ID | Maps to | Type |
|---------|---------|------|
| `doddle.tool.v1.ahrefs.backlinks` | Site Explorer — Backlinks (`GET /v3/site-explorer/all-backlinks`) | read |
| `doddle.tool.v1.ahrefs.referringDomains` | Site Explorer — Referring Domains | read |
| `doddle.tool.v1.ahrefs.anchors` | Site Explorer — Anchors | read |

**Read-only.** Ahrefs exposes no write surface here, so no approval gate is required.

## Setup

1. Ahrefs account on Lite or higher.
2. Connect the MCP server from a supported AI client and complete the OAuth consent screen, or
   generate an MCP-scoped key manually.
3. Keep the key in the environment or a secret store — never in a blueprint or a prompt.

## Used By

- `seo-backlinks`, `seo-digital-pr` (doddle-seo-geo-skills) — `ahrefs.backlinks`
