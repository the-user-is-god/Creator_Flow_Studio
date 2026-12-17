# AI Provider Architecture
*Version 0.3. **[V]** = implemented in `editing/llm.py` · **[P]** = specified.*
## 1. Principles
Not tied to one provider; capability-aware; per-task routing; local-first; **no media/transcript leaves the device unless an external provider was explicitly configured and acknowledged**; keys only in the OS vault (interim: process environment, D-15); model output is always schema-validated.
## 2. Interfaces
[V] `LLMClient.chat(system, user, images?, task, data_classes)` + `ask()` (JSON-schema-guided, bounded repair, then `LLMError`). Covers any OpenAI-compatible endpoint (local servers, OpenRouter, NVIDIA, custom). [P] `TranscriptionProvider`, `TTSProvider`, `ImageProvider`, embeddings; native-API adapters where an API is not OpenAI-compatible.
## 3. Data model [P] (tables specified; interim config in `Settings.llm_*`)
`ai_provider_configs` (endpoint, locality, vault ref, health, **disclosure acknowledged at**), `ai_model_configs`, `ai_model_capabilities` (text, json_output, vision, audio_understanding, transcription, embeddings, tool_use — each **verified by a probe**, not assumed), `ai_task_routing` (script_generation, fact_checking, video_understanding, reference_analysis, scene_classification, clip_ranking, metadata_suggestion, performance_analysis, transcription → model, fallback, `local_only`, cost/latency preference), `ai_usage_records`.
## 4. Behaviour
* `local_only` forbids any external fallback; if the local model lacks a capability the task is *unavailable* (with reason), not silently rerouted.
* [V] external provider without acknowledgement → job creation fails `llm_disclosure_required`; with `use_llm=false` the heuristic path runs and sends nothing.
* [V] usage records capture task, model, locality, **data classes sent**, tokens, latency; prompts/responses are not stored.
* [V] transient errors (429/5xx/timeouts) retried 3×; the error text never contains the URL or key.
* Cost control [P]: per-task token ceilings, spend limit feeding the automation kill switch.
## 5. Prompts are part of the contract
System prompts live next to the code that validates their output (`clipping._SYSTEM`, `reference._VISION_SYS`, `planner.select_moments`); changing a prompt requires re-running the fixture tests and (Phase gate) the human-rated baseline.
