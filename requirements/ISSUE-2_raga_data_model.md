# Issue 2: Raga Authoring & Intonation Model

## Scope
Define JSON-based **raga profiles** supporting:
- Carnatic and Hindustani systems
- Swara variants (R1/R2/R3 etc.)
- Contextual intonation rules
- Ornament defaults per raga

## Key Decisions
- Store pitches as ratios/cents relative to Sa
- Allow ascent/descent rules
- Support contextual pitch shifts

## Related ADRs
- ADR-001: Pitch as a Continuous Trajectory

## Dependencies
- Issue 1: Shruti & Pitch Engine
- Issue 6: Practice Mode UX
