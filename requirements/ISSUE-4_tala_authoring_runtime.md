# Issue 4: Tala Authoring Model & Runtime Engine

## Scope
Design tala as a **cycle-first temporal framework**:
- Tala authoring JSON (Adi, Teental, etc.)
- Runtime scheduling engine
- Laya as tempo parameter

## Key Decisions
- Separate tala (structure) from laya (rate)
- Sample-accurate scheduling
- Lookahead-based event generation

## Related ADRs
- ADR-002: Tala as Cyclic Framework, Not Metronome

## Dependencies
- Issue 5: Tala Audio Cue Synthesis
- Issue 6: Practice Mode UX
