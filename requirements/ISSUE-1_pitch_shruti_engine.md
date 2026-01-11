# Issue 1: Shruti & Pitch Engine (Continuous Microtonal Core)

## Scope
Design and implement the **continuous pitch engine** supporting:
- Sa-relative tuning
- Microtonal swaras (22 shruti capability)
- Raga-aware intonation
- Gesture-driven pitch trajectories (meend, jaru)

## Key Decisions
- Pitch represented as **continuous cents relative to Sa**
- Soft attractor-based snapping (not quantization)
- Pitch as a **trajectory**, not note events

## Related ADRs
- ADR-001: Pitch as a Continuous Trajectory

## Dependencies
- Issue 2: Raga Authoring & Intonation Model
- Issue 3: Gesture Heuristics & Ornament Inference
