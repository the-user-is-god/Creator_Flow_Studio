# OAuth and Developer App Setup (BYO)
*Version 0.3. **[P]** — not implemented; DB models exist unused. Facts per platform: [PLATFORM_CAPABILITY_MATRIX](PLATFORM_CAPABILITY_MATRIX.md).*
## 1. Three layers (never mixed)
**Layer 1 — developer app:** `DeveloperAppConfig` (client id, redirect, scopes, verification status; secret → vault ref). **Layer 2 — creator authorisation:** one OAuth transaction + token set per social account. **Layer 3 — capability:** per (account, operation) `SocialAccountCapability` with a reason.
## 2. Desktop flow (all providers, provider-specific classes)
1. `POST /oauth/{provider}/start {developer_app_id[, account_id]}` → server generates random `state` (stored **hashed**, single-use, ≤10 min, bound to the user/session), PKCE verifier (vault ref) and challenge using the provider's **encoding** (base64url or hex), opens a loopback listener on `127.0.0.1:<ephemeral>` and returns the authorisation URL for the **system browser**.
2. Callback hits the listener (not an arbitrary frontend-supplied URL); validate `state` (constant time), consume it, exchange the code (client secret from the vault where the provider requires it), receive tokens.
3. Tokens → vault (`cfs:<provider>/<id>`); DB keeps scopes, expiry, rotation time, refresh status. **Never** returned by the API, logged, or exported.
4. Discover accounts (YouTube channels; FB Pages + linked IG professional accounts; TikTok creator) → `social_accounts` + capability probes.
5. Refresh before expiry; on `invalid_grant`/revocation → `reconnect_required`. Rotate refresh tokens when the provider rotates them.
6. Disconnect = revoke (where supported) + delete vault entries + mark account disconnected (publishing history retained).
## 3. If a provider cannot do a safe local exchange
Document the exact limitation and offer a **customer-controlled** alternative (their own VPS callback via the VPS mode). A CreatorFlow-hosted callback is not an option (D-01).
## 4. Customer setup guides (to ship in-app, one page per provider)
Create the developer app → set redirect URI (loopback for Google/TikTok; exact registered URI for Meta) → request the minimum scopes → set consent screen to *In production* (Google) → paste client id/secret → connect → read the capability report. Each step shows what will and will not work (e.g. TikTok: private-only until audited).
## 5. Tests [P]
Mock servers per provider: valid/invalid/expired/reused state, PKCE both encodings, token-exchange errors, rotation, revoked token, partial scope grant, callback on wrong port, redirect URL from frontend rejected.
