
To build a virtual device (Android + iPad) that is fully compatible with both **Carnatic and Hindustani**, you must design it as a **rāga-centric, drone-anchored, microtonal, continuous-pitch instrument** rather than a _“keyboard with Indian scales.”_

Below is what needs to be done, organized as a build blueprint.

## 1) Define “Compatibility” as Functional Requirements

A device that is truly compatible must support all of the following, natively:

### Pitch and tuning
    - **Sa**-based relative tuning (user selects tonic; everything is relative to Sa)
    - **Microtonal note placement** (not fixed 12-TET)
    - **Rāga-dependent intonation** (same swara can shift by context; especially Hindustani)

### Performance grammar
    - **Continuous pitch control** (meend/portamento, kampita/andolan, jaru, spuritam, etc.)
    - **Gamakas as first-class features**, not afterthought effects
    - **Stable drone alignment** (tanpura-style harmonic field and sympathetic reinforcement)

## System integration
    - MIDI input/output with microtonal support
    - DAW/plugin integration (iPad: AUv3 strongly recommended; Android: less standardized, but MIDI + audio export is expected)
    - Export/render (audio + MIDI with pitch data preserved)

If you skip any of these, you will end up “Indian scale mode,” not “Carnatic/Hindustani compatible.”

## 2) Choose a Sound Engine That Can Survive Microtonality + Ornaments
You need an engine that can do **smooth pitch trajectories** with low artifacts.

Recommended synthesis approaches

1. Physical modeling (best for expressive continuous pitch)
    Pros: natural pitch bends and ornament response, timbral realism
    Cons: higher DSP complexity

2. Wavetable / VA with high-quality pitch interpolation
    Pros: efficient, controllable, clean
    Cons: can sound synthetic unless voiced well

3. Sample-based with time-stretch + pitch-shift
    Pros: familiar instrument tone
    Cons: ornaments can sound “warbly” if pitch shifting is not excellent

A practical product often uses a hybrid:
    - Modeled/VA core for ornament fidelity
    - Optional sample layers for realism

