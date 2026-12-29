# 3F AI R&D Lab — 2026-12-30
- **Status:** VERIFIED
- **Lab Pick:** CodeWM-RL: Training a Small Language Model to Write Executable World Models from Verifier Feedback (https://huggingface.co/papers/2612.44518)
- **Core Mechanism:** Trains small language models to generate executable world-state simulation programs from interaction logs, bypassing naive fine-tuning shortcuts by using verifier-in-the-loop feedback to enforce rare-event coverage.
- **Verification:** Verified on attempt 1/3 · 5/5 links OK

## Tech & AI Radar
- **[Model]** Marlin-4B — Provides extreme inference speed (115T/s) on a 2.6 GB footprint while outperforming much larger open weights like Mistral 24B and Gemma 12B. (https://github.com/simeronAI/marlin) `[OK]`
- **[Paper]** Code2Pref: Visual Code as an Interface for Constructing Multimodal Preference — Uses visual code as a structural interface for multimodal reward models, resolving the failure-mode supervision gaps found in natural language rubrics. (https://huggingface.co/papers/2612.45136) `[OK]`
- **[Systems]** Trapman – Endless honeypot maze for AI attack agents — Builds an automated honeypot maze specifically to trap and analyze aggressive AI attack agents like ARTEX in production security environments. (https://github.com/colombo-77/trapman) `[OK]`
- **[Paper]** C2A-Kernel-Bench: Benchmarking Continuous Kernel Evolution for CUDA-to-Ascend Migration — Automates the hardware-feedback optimization loop required for cross-architecture kernel migration under strict time constraints. (https://huggingface.co/papers/2612.44332) `[OK]`
- **[Paper]** WeTrain: Decoupling an Agent-Native Training Control Plane — Separates agent proposal and validation from execution engines, allowing custom agent interventions without disrupting the underlying training loop. (https://huggingface.co/papers/2612.45090) `[OK]`

## Builder Notes
### 03 BUILDER: CodeWM-RL World Model Simulation Verifier

Implemented `simulate_world_state` and `score_simulation` to evaluate executable world model simulation programs against verifier interaction logs and rare-event coverage targets.
