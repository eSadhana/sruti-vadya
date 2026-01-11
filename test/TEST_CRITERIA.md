# Test Criteria — Shruti / Raga / Tala Instrument

This document defines **musical, technical, and UX acceptance tests**.
A feature is considered complete only if it passes *both* technical and musical criteria.

---

## 1. Pitch & Shruti Engine Tests

### 1.1 Sa-relative Stability
- Changing Sa updates all pitches without discontinuity
- No audible zipper noise or phase reset
- Error < ±1 cent after stabilization

### 1.2 Continuous Pitch
- Glides are smooth (no stepping) at all speeds
- Pitch resolution sufficient for < 5 cent movements
- Fast motion suppresses snapping and lock visuals

### 1.3 Shruti Lock
- Lock engages only after dwell + stability
- Lock disengages immediately on fast motion
- Lock never forces pitch against clear user intent

---

## 2. Raga & Intonation Tests

### 2.1 Swara Accuracy
- Target swaras align with defined ratios/cents
- Ascending/descending rules respected
- Contextual pitch shifts applied correctly

### 2.2 Raga Grammar
- Forbidden transitions are not attractors
- Allowed transitions show stronger pull
- Phrase-dependent rules override static targets

---

## 3. Gesture & Ornament Tests

### 3.1 Meend / Jaru
- Monotonic pitch motion detected correctly
- No unintended snapping mid-glide

### 3.2 Andolan
- Detected only in 0.4–2 Hz range
- Asymmetric behavior preserved
- Suppressed when instability is high

### 3.3 Kampita
- Anchored oscillation (not generic vibrato)
- Landmark swaras used as bounds

---

## 4. Drone & Resonance Tests

### 4.1 Drone Quality
- No looping artifacts
- Harmonic alignment with Sa and Pa
- Stable across sample rates

### 4.2 Resonance Lock
- Resonance reinforces pitch, not masks it
- Decays naturally after release
- No feedback runaway

---

## 5. Tala Runtime Tests

### 5.1 Cycle Accuracy
- No drift after 10+ minutes
- Correct wrap at cycle boundary

### 5.2 Sam / Arudi Timing
- Sample-accurate audio cues
- Visual cues within ±1 frame
- Haptics within platform tolerance

### 5.3 Laya Changes
- Tempo ramps produce no double/missed cues
- Phase continuity preserved

---

## 6. Audio Cue Synthesis Tests

### 6.1 Click-free Playback
- No transient clicks at cue onset
- Envelope shape verified via waveform inspection

### 6.2 Timbre Balance
- Cues audible at low gain
- Never mask Sa in typical registers

---

## 7. Practice Mode UX Tests

### 7.1 Feedback Correctness
- Feedback reflects *post-phrase* accuracy
- No mid-phrase correction pressure

### 7.2 Learning Validity
- Users improve pitch stability over sessions
- Visuals fade as stability increases

---

## 8. MIDI / MPE Tests

### 8.1 Pitch Integrity
- Exported MIDI reproduces pitch within tolerance
- Pitch bend range metadata included

### 8.2 Polyphony
- Independent pitch per touch in MPE mode
- No channel reuse before note-off

---

## 9. Regression Guards

- No feature introduces grid-based timing by default
- No discrete-note fallback without explicit user choice

---

## Exit Criteria
A release is acceptable only if:
- One raga passes all above tests
- Continuous expressive play feels natural to trained musicians
