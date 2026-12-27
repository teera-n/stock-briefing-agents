# 3F AI R&D Lab — 2026-12-27
- **Status:** VERIFIED
- **Lab Pick:** Project Skymetal: Incrementally Porting Bazel from Java to Rust (https://github.com/bazelbuild/bazel/issues/32824)
- **Core Mechanism:** Replaces legacy JVM-based build system components with memory-safe, high-concurrency Rust modules via incremental C-ABI and JNI/FFI boundaries.
- **Verification:** Verified on attempt 1/3 · 4/4 links OK

## Tech & AI Radar
- **[Model]** Frontier AI arrives in laptop-sized open models approximately 11 months later — Quantifies the exact lag between proprietary frontier models and consumer-run open weights, showing edge hardware is rapidly gaining state-of-the-art capability. (https://epoch.ai/data-insights/laptop-open-models-eci-gap) `[OK]`
- **[Systems]** OSAI Defense: AI You Control, Not AI That Controls You — Focuses on user-governed system boundaries and deterministic intervention frameworks to prevent runaway autonomous agent behaviors. (https://osaidefense.org/) `[OK]`
- **[Paper]** New Model Decay — Highlights how model performance degrades in production pipelines due to drifting system prompts, environment updates, and shifting user dependencies. (https://jeremycai.com/writing/new-model-decay) `[OK]`
- **[Systems]** Proxmox VE flaw lets container console users run commands as root on the host — Critical hypervisor/container escape vulnerability that directly impacts local AI sandbox security and isolated multi-tenant code execution environments. (https://www.stepsecurity.io/blog/proxmox-cve-2026-157312-spiceterm-console-root) `[OK]`

## Builder Notes
### 03 BUILDER - Project Skymetal: Bazel Rust Port Risk Analyzer

Implemented pure-Python prototype for evaluating incremental migration risk of JVM build components to Rust via FFI/C-ABI boundaries.

- **Functions**: `analyze_migration_risk(components)` and `filter_safe_components(components)`.
