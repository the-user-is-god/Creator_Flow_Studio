# Platform Capability Matrix (BYO developer app)
*Version 0.3. Verified against official documentation on **2026-12-15**; platform rules change often, so every row names its source and each integration must re-check before release. **[V]** = read in official docs today · **[U]** = not verified here (do not rely on it).*

## 1. Authorisation (desktop public client)
| | Google / YouTube | Instagram (Instagram Login) | Facebook Pages / IG (Facebook Login) | TikTok |
|---|---|---|---|---|
| Installed-app flow | **[V]** Desktop-app client, system browser, loopback `http://127.0.0.1:<port>` or `[::1]` | **[V]** Business Login for Instagram; redirect must exactly match a URI registered in the app dashboard | [U] standard Facebook Login; localhost redirects generally permitted for apps in development mode | **[V]** Login Kit for Desktop; `localhost`/`127.0.0.1` redirects with a port (HTTP allowed) |
| PKCE | **[V]** required for desktop; S256 (base64url) | [U] not stated in the pages read | [U] | **[V]** required; **challenge = hex-encoded SHA-256** (differs from Google) |
| Client secret in token exchange | **[V]** issued for desktop clients but cannot be treated as confidential | **[V]** app secret used in code exchange | [U] | **[V]** `client_secret` required |
| Implication | customer enters client id (+secret) → vault | same | same | same; secret is the *customer's own* in BYO, which is why BYO is viable without a CreatorFlow server |
Hence `DeveloperAppConfig.pkce_challenge_encoding` and **provider-specific** OAuth classes; a shared PKCE helper would break TikTok.

## 2. Practical friction for customers
* **Google:** an app left in *Testing* (external) has authorisations expiring after **7 days** and ≤100 test users **[V]**. Customers should set the consent screen to *In production* (shows an "unverified app" warning for sensitive scopes — acceptable for one's own account). CreatorFlow must detect `invalid_grant` and surface `reconnect_required`.
* **YouTube upload policy changed in 2026 [V, revision history]:** videos uploaded by *unverified* API projects are **no longer forced private** (2 Nov 2026); upload quota moved to a per-method bucket (reported default ≈100 uploads/day — confirm in the customer's console); `paidProductPlacementDetails.hasPaidProductPlacement` **no longer defaults to false** (16 Nov 2026) so the publishing contract makes `paid_product_placement` an explicit field; synthetic-media disclosure is `containsSyntheticMedia`. Older documentation (still cached on some pages) says the opposite on privacy — treat the revision history as authoritative and re-test.
* **TikTok [V, docs updated 2026-10-27]:** public **Direct Post requires an app audit**; unaudited clients can only post **private** (error `unaudited_client_can_only_post_to_private_accounts`) with tight user/daily limits (as read: few users per 24 h, per-creator daily cap — confirm). `video.upload` (send to the creator's inbox as a draft) works without audit. Content Sharing Guidelines require the **user to see/edit metadata and explicitly consent per post** → *unattended full automation to TikTok is not compliant with the API's own UX rules*; supported automation level for TikTok = draft-to-inbox or per-post confirmation.
* **Meta [V]:** Instagram has two API configurations; the Instagram-Login one needs **no Facebook Page**. Only **professional (business/creator)** accounts can publish. Publishing supports images, videos, Reels, carousels; video may be supplied by public URL **or resumable upload** (the latter fits a local-first app). A publishing-limit endpoint exists. For apps used only on accounts the customer owns/administers, app roles with standard access are expected to suffice without App Review **[U — confirm in the customer's app]**.

## 3. Operation matrix (what CreatorFlow may claim)
| Operation | YouTube | Instagram | Facebook Page | TikTok |
|---|---|---|---|---|
| Read profile / account discovery | scope `…/youtube.readonly` (channel) [U exact scope list for minimal set] | `instagram_business_basic` **[V]** | Page list via Graph [U] | `user.info.basic` [U] |
| Publish video | `youtube.upload` **[V]**; per-project quota | `instagram_business_content_publish` **[V]** | `pages_manage_posts` family [U] | `video.publish` **[V]** + audit for public; `video.upload` for drafts **[V]** |
| Read analytics | `yt-analytics.readonly` **[V]** | insights permissions [U] | `read_insights` [U] | video list/query fields [U] — **limited** |
| Public posting available to an un-reviewed BYO app | **Yes** (since 2026-11-02) **[V]** | Own accounts, expected yes [U] | [U] | **No** until audited **[V]** |
The capability engine (`SocialAccountCapability`) must derive status from *granted scopes + live probe + static rules above*, and always return a reason; unknown cells stay `unknown`, never `ready`.

## 4. Sources (retrieved 2026-12-15)
Google OAuth for desktop apps: developers.google.com/identity/protocols/oauth2/native-app · YouTube Data API revision history (developers.google.com/youtube/data/revision_history) · Google OAuth app audience/testing status (support.google.com/cloud/answer/15549945) · TikTok Login Kit for Desktop and OAuth user token (developers.tiktok.com/doc/login-kit-desktop, …/oauth-get-a-user-access-token) · TikTok Content Posting API Direct Post reference and Content Sharing Guidelines (developers.tiktok.com) · Instagram Platform overview, content publishing and Business Login (developers.facebook.com/documentation/instagram-platform/…).
