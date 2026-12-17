# Channel Intelligence
*Version 0.3. Status **[P]** (Phase 7): contracts [V], tables specified, no collectors yet. Separate from Style Profiles by design: profiles say *how to edit*; intelligence says *what the data suggests*.*
## 1. Data
Per published item: identity (platform, account, remote id), time + timezone, title/description/hashtags, topic, format, duration, aspect, style profile **version**, extracted edit features (cuts/min, caption density, hook type), and **snapshots** at 1d/7d/28d/lifetime with the *original* metric names and versioned definitions (`analytics_metric_definitions`). Normalised names only where meaningful (views). Missing/restricted metrics are stored as such. Imported history from before CreatorFlow is read-only (`origin=imported`).
## 2. Analysis rules
Compare **only like with like**: same platform, same observation window, similar content age, comparable format/duration band; baselines per account/format/metric (median, quartiles); robust statistics (medians, IQR, bootstrap intervals), outliers flagged and counted, never silently dropped; minimum group size 5 to report anything; scanning many features applies multiple-comparison control; audience-change breaks (follower jumps) split baselines.
## 3. Recommendations (contract-enforced)
Each carries statement, reasoning, evidence rows (sample sizes, groups, values, interval, window, outliers excluded), comparison group, confidence (`low|low_medium|medium|high`), limitations (≥1), trade-offs, optional experiment. **A sample < 10 cannot be medium/high; correlational evidence cannot be high** [V in contract tests]. Wording never claims causation.
## 4. Feedback loop
Accept/reject/edit/ignore/test recorded; accepted recommendations are linked to the content that used them; after the experiment's window, outcome is compared with the pre-registered primary metric and the recommendation's confidence is raised/lowered or retired. Experiments alternate arms within one account (`same_account_alternating`) with ≥ `min_posts_per_arm`.
## 5. Influence on clipping
Only through `channel_history`, capped at weight 0.15, shown in the score breakdown with its low confidence; it cannot veto or boost past the integrity filters.
## 6. Platform reality
YouTube provides rich analytics (`yt-analytics.readonly`); other platforms expose less or need extra permissions/approval — dashboards must show "not available" with the reason, not zeros.
