# ADR-001: Pitch as a Continuous Trajectory

## Status
Accepted

## Context
Indian classical music treats pitch as fluid and contextual.

## Decision
Model pitch as a **continuous trajectory** in cents relative to Sa,
rather than discrete MIDI notes.

## Consequences
- Enables meend, andolan, kampita naturally
- Requires MPE / pitch-bend based MIDI export
