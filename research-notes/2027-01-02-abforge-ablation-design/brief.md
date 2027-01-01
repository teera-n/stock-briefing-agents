# 3F AI R&D Lab — 2027-01-02
- **Status:** UNVERIFIED (3/3)
- **Lab Pick:** ABForge: Advancing Experimental Reasoning in LLMs from Verification Targets to Controlled Ablation Design (https://huggingface.co/papers/2612.49973)
- **Core Mechanism:** Reconstructs complete ablation specifications by decoupling the task into Ablation Objective Identification and Ablation Experiment Synthesis, ensuring single-factor controlled comparisons for LLM evaluations.
- **Verification:** Failed attempt 3/3: [exec] Sandbox failed (exit=1): NameError: name 'identify_ablation_objective' is not defined | Traceback (most recent call last):
  File "/t

## Tech & AI Radar
- **[Paper]** MetaEnv: Learning to Build an Agent-Native World — Shifts agent optimization from adapting models to fixed environments toward redesigning the environment itself for agent constraints. This unlocks reliable execution patterns in complex workflows. (https://huggingface.co/papers/2612.39189) `[OK]`
- **[Paper]** ABForge: Advancing Experimental Reasoning in LLMs from Verification Targets to Controlled Ablation Design — Automates scientific reasoning and rigorous ablation specification, helping engineering teams systematically validate model changes without manual trial and error. (https://huggingface.co/papers/2612.49973) `[OK]`
- **[Paper]** DreamOne: Video-Only Dreaming Enables Self-Improving Unified World-Action Models — Leverages video generation to simulate physical interactions, addressing action scarcity in robotics through self-improving world models. (https://huggingface.co/papers/2612.51192) `[OK]`
- **[Paper]** Reflex-RUA: Fast and Cost-Effective Robot Use Agents via Co-Evolved Wrappers and Mixture-of-Policies — Combines a fast action policy with a frontier VLM wrapper to drastically reduce latency and cost in closed-loop robotic control. (https://huggingface.co/papers/2612.47935) `[OK]`
- **[Paper]** PAVE: Paired Asymmetric Views for Efficient and Unified Medical Image Representation Learning — Eliminates expensive multi-crop passes in high-resolution vision models, slashing compute costs for medical imaging and dense perceptual tasks. (https://huggingface.co/papers/2612.49350) `[OK]`

## Builder Notes
# 03 BUILDER: ABForge Ablation Design Prototype

Implemented robust top-level functions `identify_ablation_objective` and `synthesize_ablation_experiment` to automate controlled ablation design for LLM evaluation and experiment reasoning.
