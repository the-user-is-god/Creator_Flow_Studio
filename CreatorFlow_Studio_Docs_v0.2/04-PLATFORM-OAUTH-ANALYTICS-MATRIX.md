# Platform Integration, OAuth and Analytics — Decision Matrix
**Version:** 0.2  
**Important:** Platform products, scopes, app-review rules, quotas and supported account types change. Verify current official documentation before implementation and before each release.

## 1. The three separate requirements

| Requirement | What it does | Who usually configures it |
|---|---|---|
| Developer app / API product | Registers the integration and requests access to platform APIs | CreatorFlow integration owner; optionally customer in BYO mode |
| OAuth authorization | Lets a specific creator grant access to their account | Each creator, for each account |
| API scope / app review / eligibility | Determines which operations the integration and account may perform | App owner obtains app access; creator grants scopes; platform checks account eligibility |

**Do not describe this as “every user needs an API key.”** That is not universally true. A user-specific OAuth token is different from an app client ID/secret or an API key.

## 2. Use cases

| Feature | OAuth needed? | Developer app/API access needed? | Notes |
|---|---:|---:|---|
| Upload/publish a video | Yes, for the creator's account | Yes, for the integration/API product | OAuth alone does not guarantee public publishing. Check app review, scopes, account type, content rules and visibility limits. |
| Read private channel analytics | Yes | Yes, with analytics API access | Request read-only analytics scopes separately from publishing scopes. |
| Read public profile/video metadata | Often yes or app-specific | Yes | Public data does not mean unrestricted scraping; use supported APIs and terms. |
| Save local editing preferences | No | No | Entirely local. |
| Analyze a local video file | No social OAuth | No social developer app | Requires local media/model tooling or an explicitly selected external AI provider. |
| Recommend hashtags from the user's own history | Analytics OAuth/API for source metrics | Yes for the metrics API | Recommendations can be computed locally after data retrieval. |
| Recommend currently trending hashtags | Not necessarily social-account OAuth | Depends on permitted trend source/API | Do not promise live trends from historical channel data alone. |

## 3. Initial platform plan

### YouTube
- Publishing: YouTube Data API, with OAuth scope appropriate for video upload/management.
- Channel analytics: YouTube Analytics API, which requires OAuth authorization and the `yt-analytics.readonly` scope for non-monetary analytics; monetary data needs a separate monetary scope and appropriate account access.
- Google supports desktop OAuth using a loopback redirect for Windows/macOS/Linux desktop applications. Follow current Google installed-app guidance and use the supported client type.
- The Google Cloud project, API enablement, consent configuration and applicable verification/audit requirements are app-level concerns, not per-video user API keys.
- Sources: https://developers.google.com/identity/protocols/oauth2/native-app ; https://developers.google.com/youtube/analytics/channel_reports ; https://developers.google.com/youtube/analytics/reference

### Instagram / Facebook
- Use Meta's supported Instagram and Facebook API products and the corresponding account types and permissions.
- Publishing and insights require distinct permissions/capabilities. Instagram professional-account eligibility and the chosen Login/API path matter.
- The Meta app owner must configure the app and obtain the access level/review required for the intended customer distribution.
- Do not assume a personal Facebook profile can be published to in the same way as a Facebook Page.
- Confirm the current supported OAuth redirect requirements before choosing a fully local callback design.
- Official starting point: https://developers.facebook.com/docs/

### TikTok
- TikTok developer app/API product access and scopes must be configured for the relevant feature.
- Display API uses OAuth and scopes such as `user.info.basic` and `video.list` for profile/public-video display. This does not itself grant Direct Post publishing.
- Content Posting API is a separate integration with its own product access, scopes, audit and visibility restrictions.
- Distinguish video metadata access from analytics metrics; do not assume Display API supplies full creator analytics.
- Sources: https://developers.tiktok.com/docs/en/display-api-get-started ; https://developers.tiktok.com/docs/en/display-api-overview

## 4. OAuth architecture for a local desktop app

- Prefer a provider-supported public/installed-app flow with PKCE and loopback redirect.
- Never embed a confidential client secret in a distributed binary.
- Some providers require a registered HTTPS callback or confidential token exchange. For those providers, choose explicitly between:
  1. a customer BYO developer app and supported local/public-client flow, if available;
  2. an optional customer-operated callback service; or
  3. a minimal optional integration relay operated by the product publisher.
- If the product insists on zero hosted backend, do not silently depend on option 3. Validate the provider's exact redirect and token-exchange rules before promising a local-only integration.
- Store tokens in the OS credential vault. The local database stores only a credential reference, expiry, scopes and account metadata.

## 5. Capability matrix stored per account

For each account and operation, store:
- account connected: yes/no;
- granted scopes;
- token expiry/refresh state;
- developer app/API product status;
- review/verification status;
- account type and eligibility;
- supported upload formats;
- privacy/visibility modes;
- analytics metrics available;
- quota/rate-limit state;
- last successful test and diagnostic.

A green “connected” badge must not imply “all features enabled.”
