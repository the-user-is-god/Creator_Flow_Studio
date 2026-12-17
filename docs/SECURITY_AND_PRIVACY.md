# Security and Privacy
*Version 0.3. Implemented controls are **[V]** (tested in C-flow); the rest are required designs **[P]**. Condensed — a full threat model is still to be written.*

## Trust boundaries
Client → API (never trusted for being on localhost) · API → worker subprocess (isolated, allow-listed env, no DB) · worker → filesystem (path-safe, per-job dirs) · backend → AI/social services (explicit, disclosed).

## Implemented [V]
Loopback bind default; Host allow-list (DNS-rebinding), Origin check on state-changing requests, explicit CORS list; desktop pairing token (random per launch, 0600 file) and VPS Argon2id passwords; hashed session tokens; CSRF for cookie auth; login throttling; request-size limit; security headers; log redaction (tokens, bearer headers, JWTs, `key=value` secrets, URL query secrets) and query-free access logs; path traversal/symlink/NUL/backslash defences; workers run fixed argv without a shell and receive an allow-listed environment; the **LLM API key reaches a worker only through its process environment, only for jobs prepared with an LLM, and never in request files, events or API output** (tested); external LLMs refused without a data-disclosure acknowledgement (tested).

## Required next [P]
OS credential vault (keyring) and token encryption (nothing stores platform tokens yet); `Job.input_paths` absolute-path exposure removed for legacy jobs; backup encryption; dependency/update policy; VPS: TLS reverse proxy, firewall, persistent encrypted volume, master key outside the DB.

## AI / data disclosure (editing engine today)
| Task | Data sent to the configured model | Local-only possible |
|---|---|---|
| clip ranking, moment selection | transcript text (≤~2.5 k chars per window) | yes (local endpoint) |
| reference vision analysis | up to 8 JPEG frames (540 px wide) | yes (vision-capable local model) |
Nothing is sent if `use_llm` is false (heuristic path). The worker records what class of data each call carried (`ai_usage` document; `ai_usage_records` table [P]). Prompts and responses are not stored.

## Known limitation
`transcript import` bodies are bounded by `CFS_MAX_REQUEST_BYTES` (2 MiB default) — long word-timed transcripts may need a larger limit (Q-10).
