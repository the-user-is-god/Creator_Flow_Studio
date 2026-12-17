# Automation Policies
*Version 0.3. Specification [P] except the primitives already in code: `has_external_side_effects` + confirmation-gated retry **[V]**, project approval gate before final render **[V]**, QC failure keeps project in review **[V]**.*
## Levels
1 **Manual** · 2 **Assisted** (AI prepares; user approves each step) · 3 **Review-and-publish** (planning+render automatic; publish needs approval) · 4 **Conditional** (runs under policy limits) · 5 **Full** (produce→render→publish→collect, within limits). Recommended default for new installs: **Level 2** (Q-09). Today the product behaves as Level 2.
## Policy object (`automation_policies`)
Scope (workflows, accounts, platforms, content types) · limits (max publishes/day per account, spend cap, max concurrent jobs, allowed time windows) · gates (min QC result = pass, optional min clip score, mandatory approval list) · retry policy (bounded; never for ambiguous publishes) · notifications on failure · **global pause/kill switch** (`app_settings`, checked before every automated action and by the scheduler).
## Hard rules
1. Failed validation, failed QC or an `ambiguous` publish **stops automation for that item** and notifies; it is never treated as success.
2. Automation cannot exceed platform capability: preflight must be `ready` for the destination.
3. **TikTok** unattended public posting is outside the platform's own consent rules (see matrix) → highest supported level there is draft-to-inbox or per-post confirmation (Q-06).
4. External AI use under automation still needs the provider's disclosure acknowledgement.
5. Every automated decision records which policy authorised it (`clip_selections.automation_policy_id`, `publishing_jobs.automation_policy_id`).
## Chaining
`PipelineOrchestrator` (planned) creates the next job (plan → render → publish) after result ingestion if the policy allows; no new queue.
