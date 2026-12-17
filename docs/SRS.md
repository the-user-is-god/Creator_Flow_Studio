# Software Requirements Specification (system view)
*Version 0.3. Requirements: [PRODUCT_REQUIREMENTS](PRODUCT_REQUIREMENTS.md). Architecture: [SYSTEM_ARCHITECTURE](SYSTEM_ARCHITECTURE.md).*

## 1. Context and interfaces
| Interface | Direction | Protocol | Notes |
|---|---|---|---|
| UI ↔ backend | local | HTTP/JSON on `127.0.0.1`, SSE for events | Bearer (desktop) or cookie+CSRF (browser/VPS) **[V]** |
| Backend ↔ workers | local | argv + `request.json`, stdout JSON events, `result.json` | **[V]** isolated, allow-listed env |
| Backend/worker ↔ FFmpeg/ffprobe | local | fixed argument arrays | no shell, no user/AI-supplied filters |
| Backend/worker ↔ AI providers | local or HTTPS | OpenAI-compatible / provider SDK | only after data-disclosure acknowledgement |
| Backend ↔ social platforms | HTTPS | provider-specific OAuth2 + REST | customer's own developer app (BYO) |
| Backend ↔ OS vault | local | `keyring` abstraction | [P] |

## 2. State models (reconciled; supersedes v0.2 §4)
* **Job status** (execution; **[V] C-flow `modules/jobs/state.py`**): `pending, queued, starting, running, cancelling, cancelled, completed, failed, interrupted, retry_waiting`. v0.2's `validating/analyzing/planning/rendering/quality_check` are **ProgressEvent `stage` values**, not job states.
* **Project status:** `draft → planned → awaiting_review → approved → rendering → rendered | failed`. `awaiting_review` is a *project* state (human gate), not a job state.
* **Publishing status** (superset of C-flow `PUBLISH_STATUSES` [V] and v0.2): `pending, queued, preflight_blocked, publishing, published, failed_retryable, failed_permanent, ambiguous, needs_reconcile, authorization_failed, unsupported`. v0.2's `unknown` ≡ `ambiguous`; v0.2's `needs_authorization/scope_missing/app_review_required/account_ineligible` are **preflight capability statuses** surfaced as `preflight_blocked` + `SocialAccountCapability.status`.
* **Capability status:** `ready, needs_authorization, scope_missing, app_review_required, account_ineligible, unsupported_media, quota_exceeded, token_expired, reconnect_required, unsupported, unknown`.

## 3. Constraints
Python ≥ 3.11 **[V]**; SQLite default (WAL, FK on) **[V]**; FFmpeg with `subtitles` filter; Windows/macOS/Linux; no CreatorFlow-hosted service; small-team maintainability.

## 4. Acceptance criteria (system level)
Per-system criteria are owned by [TESTING_STRATEGY](TESTING_STRATEGY.md) §8. System-level:
1. Fresh install stores all working data under the chosen directory; deleting it removes everything except OS-vault entries (which have a documented purge).
2. No call to any CreatorFlow-operated endpoint occurs in normal operation (verified by network-allowlist test).
3. A clip can be produced end-to-end with no AI provider and no social account (local-only path).
4. Killing the backend mid-render/mid-publish never yields a false "success" or an automatic duplicate publish.
5. Tokens/keys never appear in logs, API responses, exports, error messages (redaction tests **[V]** for logs; vault/API tests [P]).
6. Restore on a clean machine reproduces projects, profiles, history, with media either restored or flagged missing.
