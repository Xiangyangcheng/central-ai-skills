---
name: reverse-engineer
description: Systematic black-box and white-box reverse engineering workflow for binaries, APKs, APIs, and scripts.
---
When asked to reverse engineer a target, execute these phases step-by-step:
1. **Reconnaissance**: Run `file`, `strings`, or inspect headers/endpoints to determine architecture, format, and dependencies.
2. **Surface Mapping**: Identify entry points, exported functions, API routes, or configuration schemas.
3. **Logic Extraction**: Decompile, disassemble (`radare2` / `objdump`), or trace data flow to uncover core algorithms and state transitions.
4. **Summary Output**: Present a clear structural breakdown, key findings, and reproducible proof-of-concept commands.
