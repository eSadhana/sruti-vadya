# Virtual Carnatic + Hindustani Shruti Synth (Android + iPad) — Design Spec (Conversation Export)

> This issue captures the full design discussion and specifications for building a virtual instrument compatible with Carnatic and Hindustani music, including microtonal shruti (22 swaras), raga/tala data models, gesture heuristics, DSP architecture, MIDI/MPE strategy, practice mode UX, and tala cue synthesis.

---

## 1. Goal

Build a **virtual device for Android and iPad** that is:
- **Sa-relative** (tonic selectable)
- **Microtonal** (not limited to 12-TET)
- **Raga-aware** (Carnatic + Hindustani)
- **Continuous pitch capable** (meend/jaru, kampita/andolan, gamakas)
- Includes **tanpura-grade drone**, **shruti lock**, and **sympathetic resonance**
- Integrates with **MIDI + MPE** and supports **MIDI export** that preserves microtonal pitch
- Includes **Practice Mode** and optional **Tala** framing without becoming a metronome

---

## 2. Core Product Requirements (Compatibility)

### Pitch and tuning
- Sa-relative tuning; user sets tonic
- Microtonal note placement (not fixed 12-TET)
- Raga-dependent intonation (swara shifts by context, especially Hindustani)

### Performance grammar
- Continuous pitch control (meend/portamento, kampita/andolan, jaru, spuritam, etc.)
- Gamakas as first-class features (trajectory operators, not generic vibrato)
- Stable drone alignment and resonance “lock”

### System integration
- MIDI input/output with microtonal support
- MPE recommended for polyphonic microtones
- Export: audio + MIDI with pitch data preserved

---

## 3. Raga Profile Data Model (JSON)

### Key concepts
- Store pitch as **cents relative to Sa** (and/or ratios relative to Sa)
- Support swara variants: R1/R2/R3, G1/G2/G3, M1/M2, D1/D2/D3, N1/N2/N3
- Optional context rules (approach dependent, ascent/descent, phrase rules)
- Performance defaults per raga/style (glide, andolan/kampita parameters)

### Example Raga JSON (illustrative)
```json
{
  "id": "hindustani_darbari",
  "name": "Darbari Kanada",
  "system": "hindustani",
  "version": 1,
  "tonic": { "reference": "Sa", "defaultHz": 240.0, "userSelectable": true },
  "scale": {
    "type": "raga",
    "aroha": ["S", "R2", "g2", "M1", "P", "d2", "n2", "S_"],
    "avaroha": ["S_", "n2", "d2", "P", "M1", "g2", "R2", "S"],
    "swaras": [
      { "id": "S",  "label": "Sa", "octave": 0 },
      { "id": "R2", "label": "Re", "octave": 0 },
      { "id": "g2", "label": "komal Ga", "octave": 0 },
      { "id": "M1", "label": "Ma", "octave": 0 },
      { "id": "P",  "label": "Pa", "octave": 0 },
      { "id": "d2", "label": "komal Dha", "octave": 0 },
      { "id": "n2", "label": "komal Ni", "octave": 0 },
      { "id": "S_", "label": "Sa'", "octave": 1 }
    ]
  },
  "intonation": {
    "mode": "ratios",
    "targets": [
      { "swara": "S",  "ratio": "1/1"  },
      { "swara": "R2", "ratio": "9/8"  },
      { "swara": "g2", "ratio": "6/5"  },
      { "swara": "M1", "ratio": "4/3"  },
      { "swara": "P",  "ratio": "3/2"  },
      { "swara": "d2", "ratio": "8/5"  },
      { "swara": "n2", "ratio": "9/5"  },
      { "swara": "S_", "ratio": "2/1"  }
    ],
    "toleranceCents": 8,
    "adaptive": { "enabled": true, "maxDriftCents": 20 }
  },
  "performanceDefaults": {
    "styleProfile": "hindustani",
    "glide": { "enabled": true, "timeMs": 180, "curve": "exp" },
    "ornaments": {
      "andolan": { "enabled": true, "depthCents": 25, "rateHz": 1.2, "asymmetry": 0.6 },
      "kampita": { "enabled": false }
    }
  },
  "rules": {
    "allowedTransitions": [
      { "from": "g2", "to": "M1", "preference": 0.9 },
      { "from": "d2", "to": "n2", "preference": 0.8 }
    ],
    "contextualIntonation": [
      { "if": { "approachFrom": "M1", "target": "g2" }, "then": { "adjustCents": -12 } }
    ]
  },
  "drone": {
    "pattern": ["S", "P", "S", "S"],
    "tuning": "just",
    "gain": 0.7,
    "overtoneModel": { "enabled": true, "brightness": 0.5, "inharmonicity": 0.02 }
  }
}
```

---

## 4. Gesture-to-Pitch Mapping + MPE Channel Allocation

### Performance surface
- **Fretless swara lane**: X = pitch (continuous), Y = ornament depth / expression, pressure = dynamics/timbre

### Pitch mapping
- `x ∈ [0..1]` across N octaves → `c_raw = 1200 * N * x`
- Raga-aware soft snap (attractor):
  - `c_out = c_raw - α(d) * d`, where `d = c_raw - c_swara`
- Modes:
  - Soft-snap default
  - Hard quantize (training)
  - Free pitch (advanced)

### Ornament operators (trajectory-based)
- Meend/Jaru: parametric curves A→B
- Andolan: slow, asymmetric oscillation around center
- Kampita: anchored oscillation through landmarks (not generic vibrato)

### MPE strategy (polyphonic microtones)
- Channel 1 = master/global
- Channels 2–16 = per-note channels
- For each touch:
  - allocate channel
  - send pitch bend + note on
  - update pitch bend as finger moves
  - note off + release channel

Pitch bend conversion (14-bit):
- `Δs = Δc / 100` semis
- `b = Δs / bendRangeSemis` clamped [-1,1]
- `PB = 8192 + 8192*b` clamped [0,16383]

MIDI export:
- Note On/Off + Pitch Bend events at ~10–20ms during glides/oscillations
- Embed metadata: bend range, tonic, raga ID

---

## 5. DSP Architecture

### Modules
- Timestamped event router (lock-free ring buffer)
- Voice manager (mono default, optional poly)
- Pitch trajectory engine (center of system)
- Sound generator (generic shruti synth)
- Drone engine (tanpura-grade; non-looping)
- Sympathetic resonance bus (filter bank keyed to Sa/Pa/Ma)
- Minimal FX (subtle reverb, limiter)

### Platform notes
- iPad: Core Audio/AVAudioEngine; AUv3 recommended
- Android: Oboe/AAudio low-latency path; robust fallback

---

## 6. MVP Roadmap (6 Milestones)

1) Foundations: audio + raga loader + Sa selection  
2) Gesture surface + continuous pitch + soft snap + basic voice  
3) Ornaments + Carnatic/Hindustani style profiles  
4) Drone + resonance lock + practice feedback  
5) MIDI/MPE I/O + export (audio + MIDI)  
6) Productization: presets, UX polish, perf hardening, AUv3, Android packaging

---

## 7. Generic Shruti Synth (Voice Spec)

### Voice chain (per voice)
- Osc A: bandlimited saw or wavetable
- Osc B: bandlimited tri/sine (body)
- Optional sub sine (low mix)
- Noise (filtered) for “air”
- SVF lowpass + modest resonance, mild keytracking
- ADSR amp
- Mild saturation (warmth)
- (Avoid default vibrato; ornaments handle pitch)

---

## 8. Parameter Spec Table + JSON Parameter Manifest

### Parameter spec table
(See included JSON manifest; the table was also defined in discussion.)

### JSON Parameter Manifest
```json
{ "manifestVersion": 1, "product": "Generic Shruti Synth", "parameters": [ "... see manifest in this issue ..." ] }
```

Full manifest content is provided separately in section **10** below.

---

## 9. Tablet UX Layout + Visual Grammar

### Tablet layout (landscape)
- **Top bar**: raga, Sa, style toggle, drone/tala access
- **Left panel**: ornaments (performance-critical)
- **Center/right**: primary performance surface (fretless lane)
- **Bottom bar**: timbre + articulation tabs (non-urgent)

### Shruti lock visual grammar
- Primary: soft **glow halo** around touch point, opacity increases as tuning improves
- Secondary: gentle pulse on nearest swara marker (only when stable)
- Practice-only: deviation meter (no numbers)

### Resonance visual grammar
- Ambient “breathing field” background driven by resonance energy
- Optional faint partial indicators near Sa/Pa/Ma

Interaction rules:
- Suppress lock visuals during fast motion
- Require stability + dwell time for confirmation
- Ornament-aware glow follows center, not extremes

---

## 10. Practice Mode UX

### Philosophy
- Reveals info that performance mode withholds; no scores/gamification.

### Practice layout (tablet)
- Header: exercise + target swara
- Left: guidance panel (target, approach, ornament constraints)
- Center: practice surface + target band + stability ring
- Bottom: deviation bar + stability indicator (no numbers)

Exercises:
- Sa alignment
- Single swara intonation
- Swara transitions
- Ornament control (andolan/kampita)
- Phrase snippets (prayoga)

---

## 11. Gesture Heuristics (Detection + Assistance)

### Derived metrics
- Δc deviation from target
- v_c pitch velocity
- S stability index (stddev in rolling window)
- Oscillation detection: freq, amplitude, zero-crossings

### Core rules
- Motion suppression: if fast → suppress lock visuals & snapping
- Stability gate: lock requires Δc < tolerance + low v + dwell
- Landing detection: entering tolerance + velocity drop + dwell triggers landing emphasis

### Ornament inference
- Meend/jaru: monotonic movement > T_min
- Andolan: 0.4–2Hz oscillation, 10–40c amplitude, sustained
- Kampita: 5–9Hz, anchored returns, landmark touches
- Accidental tremor: >8Hz, small amplitude → ignore

---

## 12. Introducing Tala + Tala Data Model

### Tala integration layers
1) Pulse awareness (ambient)  
2) Cycle awareness (sam/arudi only)  
3) Structure awareness (optional; anga/vibhag visuals)

### Tala authoring schema
- Core: `matraCount`, `groups`, `markers`, `renderHints`
- Carnatic extension: `anga`, `arudi`, `samam`
- Hindustani extension: `vibhag`, `sam`, `khali`

Examples included:
- Adi tala (chatusra jati) JSON
- Teental JSON

---

## 13. Tala Runtime Engine Model

### Core runtime objects
- TalaDefinition (immutable)
- TalaState (mutable)
- TalaClock (sample-time based)
- TalaScheduler (lookahead, ring buffers)

### CueEvent structure
- timeSample, kind (matra/marker/group/cycleStart), position, markerType, strength

### Lookahead scheduling
- Per audio callback, schedule cues in `[blockEnd, blockEnd+lookahead]`
- Separate rings for audio cues, UI cues, haptics cues

---

## 14. Tala Scheduling Algorithm (Sample-Accurate)

- Precompute `markerAtPos[1..N]`, `groupStartPos` for O(1) lookup in audio thread
- Maintain `nextBoundarySample` and increment by `samplesPerMatra`
- Tempo ramp updates affect future intervals only (avoid double/missed cues)
- Haptics scheduled with lead time `tH = tB - hapticLeadSamples`

(Full pseudocode and data structures were specified in the conversation.)

---

## 15. Audio Cue Synthesis (Non-clicky, Soft Percussion)

### Cue synthesis (recommended MVP): modal “tap” synth
- Noise burst exciter + 2–4 damped resonant modes (bandpass biquads)
- Raised-cos attack + exp decay envelope (2–6ms attack) to avoid clicks
- Post HPF to avoid masking Sa; subtle limiter on cue bus

Marker mapping:
- sam/samam: strong cue
- arudi: medium/strong (system dependent)
- tali: medium
- khali: airy/light

### Mode frequency sets and envelope times (per style)
Provided in the cueStyle JSON below.

---

## 16. CueStyle JSON (Generated)

```json
{
  "cueStyleVersion": 1,
  "schema": "tala.cueStyle",
  "styles": [
    {
      "id": "neutral_tap",
      "name": "Neutral Tap",
      "description": "Universal, non-intrusive cue. Minimal cultural imprint. Good default for practice.",
      "post": {
        "hpfHz": 140.0,
        "optionalLpfHz": 8500.0,
        "limiter": { "enabled": true, "ceilingDb": -6.0, "releaseMs": 60.0 },
        "normalize": { "enabled": true, "targetRmsDb": -24.0 }
      },
      "defaults": {
        "q": { "sam": 3.0, "tali": 3.5, "khali": 4.0 },
        "strengthToGainPow": 1.0,
        "strongEventDecayScale": 1.08,
        "strongEventTailScale": 1.10
      },
      "families": [
        {
          "id": "sam",
          "label": "Sam",
          "modes": [
            { "freqHz": 220.0, "weight": 0.45 },
            { "freqHz": 440.0, "weight": 0.35 },
            { "freqHz": 880.0, "weight": 0.20 }
          ],
          "env": {
            "attackMs": 4.0,
            "excDecayMs": 18.0,
            "ampDecayMs": 120.0,
            "tailMs": 60.0,
            "tailLevelDb": -12.0
          },
          "filters": { "hpfHz": 140.0 }
        },
        {
          "id": "tali",
          "label": "Group / Tali",
          "modes": [
            { "freqHz": 320.0, "weight": 0.40 },
            { "freqHz": 640.0, "weight": 0.35 },
            { "freqHz": 1280.0, "weight": 0.25 }
          ],
          "env": {
            "attackMs": 3.0,
            "excDecayMs": 14.0,
            "ampDecayMs": 80.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 160.0 }
        },
        {
          "id": "khali",
          "label": "Khali / Light",
          "modes": [
            { "freqHz": 1600.0, "weight": 0.45 },
            { "freqHz": 2400.0, "weight": 0.35 },
            { "freqHz": 3600.0, "weight": 0.20 }
          ],
          "env": {
            "attackMs": 3.0,
            "excDecayMs": 10.0,
            "ampDecayMs": 55.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 220.0 }
        }
      ],
      "markerMap": {
        "sam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "samam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "arudi": { "family": "tali", "gainMult": 0.90, "decayMult": 1.00, "tailMult": 0.00 },
        "tali": { "family": "tali", "gainMult": 0.85, "decayMult": 1.00, "tailMult": 0.00 },
        "khali": { "family": "khali", "gainMult": 0.70, "decayMult": 1.00, "tailMult": 0.00 }
      }
    },
    {
      "id": "soft_tabla",
      "name": "Soft Tabla",
      "description": "Hindustani-leaning cues. Sam fuller; khali airy and short. Avoids click-track feel.",
      "post": {
        "hpfHz": 120.0,
        "optionalLpfHz": 9000.0,
        "limiter": { "enabled": true, "ceilingDb": -6.0, "releaseMs": 70.0 },
        "normalize": { "enabled": true, "targetRmsDb": -24.5 }
      },
      "defaults": {
        "q": { "sam": 3.0, "tali": 3.5, "khali": 4.0 },
        "strengthToGainPow": 1.0,
        "strongEventDecayScale": 1.10,
        "strongEventTailScale": 1.15
      },
      "families": [
        {
          "id": "sam",
          "label": "Sam",
          "modes": [
            { "freqHz": 180.0, "weight": 0.42 },
            { "freqHz": 360.0, "weight": 0.28 },
            { "freqHz": 720.0, "weight": 0.18 },
            { "freqHz": 1500.0, "weight": 0.12 }
          ],
          "env": {
            "attackMs": 5.0,
            "excDecayMs": 22.0,
            "ampDecayMs": 150.0,
            "tailMs": 90.0,
            "tailLevelDb": -12.0
          },
          "filters": { "hpfHz": 120.0 }
        },
        {
          "id": "tali",
          "label": "Tali / Vibhag",
          "modes": [
            { "freqHz": 260.0, "weight": 0.30 },
            { "freqHz": 520.0, "weight": 0.28 },
            { "freqHz": 1040.0, "weight": 0.24 },
            { "freqHz": 2100.0, "weight": 0.18 }
          ],
          "env": {
            "attackMs": 4.0,
            "excDecayMs": 16.0,
            "ampDecayMs": 95.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 150.0 }
        },
        {
          "id": "khali",
          "label": "Khali",
          "modes": [
            { "freqHz": 1700.0, "weight": 0.40 },
            { "freqHz": 2600.0, "weight": 0.32 },
            { "freqHz": 3800.0, "weight": 0.18 },
            { "freqHz": 5200.0, "weight": 0.10 }
          ],
          "env": {
            "attackMs": 4.0,
            "excDecayMs": 12.0,
            "ampDecayMs": 65.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 240.0 }
        }
      ],
      "markerMap": {
        "sam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "samam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "arudi": { "family": "sam", "gainMult": 0.85, "decayMult": 0.90, "tailMult": 0.70 },
        "tali": { "family": "tali", "gainMult": 0.85, "decayMult": 1.00, "tailMult": 0.00 },
        "khali": { "family": "khali", "gainMult": 0.75, "decayMult": 1.00, "tailMult": 0.00 }
      }
    },
    {
      "id": "soft_mridangam",
      "name": "Soft Mridangam",
      "description": "Carnatic-leaning cues. Samam and arudi clear with body; boundaries shorter and tighter.",
      "post": {
        "hpfHz": 110.0,
        "optionalLpfHz": 9000.0,
        "limiter": { "enabled": true, "ceilingDb": -6.0, "releaseMs": 65.0 },
        "normalize": { "enabled": true, "targetRmsDb": -24.5 }
      },
      "defaults": {
        "q": { "sam": 3.0, "tali": 3.5, "khali": 4.0 },
        "strengthToGainPow": 1.0,
        "strongEventDecayScale": 1.08,
        "strongEventTailScale": 1.12
      },
      "families": [
        {
          "id": "sam",
          "label": "Samam / Strong",
          "modes": [
            { "freqHz": 140.0, "weight": 0.38 },
            { "freqHz": 280.0, "weight": 0.26 },
            { "freqHz": 560.0, "weight": 0.20 },
            { "freqHz": 1200.0, "weight": 0.16 }
          ],
          "env": {
            "attackMs": 3.0,
            "excDecayMs": 18.0,
            "ampDecayMs": 130.0,
            "tailMs": 70.0,
            "tailLevelDb": -12.0
          },
          "filters": { "hpfHz": 110.0 }
        },
        {
          "id": "tali",
          "label": "Anga Boundary / Medium",
          "modes": [
            { "freqHz": 220.0, "weight": 0.34 },
            { "freqHz": 440.0, "weight": 0.28 },
            { "freqHz": 880.0, "weight": 0.22 },
            { "freqHz": 1800.0, "weight": 0.16 }
          ],
          "env": {
            "attackMs": 3.0,
            "excDecayMs": 14.0,
            "ampDecayMs": 85.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 140.0 }
        },
        {
          "id": "khali",
          "label": "Light Boundary",
          "modes": [
            { "freqHz": 1400.0, "weight": 0.44 },
            { "freqHz": 2100.0, "weight": 0.30 },
            { "freqHz": 3200.0, "weight": 0.18 },
            { "freqHz": 4800.0, "weight": 0.08 }
          ],
          "env": {
            "attackMs": 3.0,
            "excDecayMs": 10.0,
            "ampDecayMs": 60.0,
            "tailMs": 0.0
          },
          "filters": { "hpfHz": 220.0 }
        }
      ],
      "markerMap": {
        "sam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "samam": { "family": "sam", "gainMult": 1.00, "decayMult": 1.00, "tailMult": 1.00 },
        "arudi": { "family": "sam", "gainMult": 0.80, "decayMult": 0.90, "tailMult": 0.80 },
        "tali": { "family": "tali", "gainMult": 0.85, "decayMult": 1.00, "tailMult": 0.00 },
        "khali": { "family": "khali", "gainMult": 0.70, "decayMult": 1.00, "tailMult": 0.00 }
      }
    }
  ]
}
```

---

## 17. JSON Parameter Manifest (Full)

```json
{
  "manifestVersion": 1,
  "product": "Generic Shruti Synth",
  "units": {
    "norm": "0..1",
    "hz": "Hz",
    "cents": "cents",
    "ms": "milliseconds",
    "q": "Q",
    "hzRate": "Hz",
    "semitones": "semitones"
  },
  "scalingFunctions": {
    "linear": { "type": "linear" },
    "expPow": { "type": "pow" },
    "logRange": { "type": "log" },
    "discrete": { "type": "discrete" }
  },
  "parameters": [
    {
      "id": "global.sa_hz",
      "label": "Sa (Tonic)",
      "group": "Global",
      "type": "float",
      "unit": "hz",
      "min": 80.0,
      "max": 600.0,
      "default": 240.0,
      "uiDefaultNorm": 0.5,
      "scaling": { "type": "log", "min": 80.0, "max": 600.0 },
      "automatable": true,
      "notes": "Use note picker + fine trim in UI; store last used. Internal reference is Sa frequency."
    },
    {
      "id": "global.sa_fine_cents",
      "label": "Sa Fine",
      "group": "Global",
      "type": "float",
      "unit": "cents",
      "min": -50.0,
      "max": 50.0,
      "default": 0.0,
      "uiDefaultNorm": 0.5,
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "Optional if you already offer fine Hz; apply after Sa_Hz."
    },
    {
      "id": "global.octave_span",
      "label": "Lane Octaves",
      "group": "Global",
      "type": "int",
      "unit": "octaves",
      "min": 1,
      "max": 3,
      "default": 2,
      "scaling": { "type": "discrete", "values": [1, 2, 3] },
      "automatable": false,
      "notes": "Affects gesture X→cents mapping only."
    },
    {
      "id": "global.style_profile",
      "label": "Style",
      "group": "Global",
      "type": "enum",
      "unit": "none",
      "default": "hindustani",
      "values": ["carnatic", "hindustani"],
      "scaling": { "type": "discrete", "values": ["carnatic", "hindustani"] },
      "automatable": true,
      "notes": "Sets default behavior for snapping, glide, ornaments; does not hard-limit user edits."
    },
    {
      "id": "raga.profile_id",
      "label": "Raga",
      "group": "Raga",
      "type": "string",
      "unit": "none",
      "default": "default_raga",
      "scaling": { "type": "discrete" },
      "automatable": false,
      "notes": "Selects raga profile JSON; typically not automated."
    },
    {
      "id": "pitch.quantize_mode",
      "label": "Quantize Mode",
      "group": "Pitch",
      "type": "enum",
      "unit": "none",
      "default": "soft",
      "values": ["off", "soft", "hard"],
      "scaling": { "type": "discrete", "values": ["off", "soft", "hard"] },
      "automatable": true,
      "notes": "Hard = nearest swara only; Soft = attractor; Off = free pitch."
    },
    {
      "id": "pitch.snap_strength",
      "label": "Snap Strength",
      "group": "Pitch",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "defaultByStyle": { "carnatic": 0.70, "hindustani": 0.35 },
      "uiDefaultNormByStyle": { "carnatic": 0.78, "hindustani": 0.60 },
      "scaling": { "type": "pow", "power": 2.2 },
      "automatable": true,
      "notes": "Attractor magnitude toward nearest allowed swara target."
    },
    {
      "id": "pitch.snap_window_cents",
      "label": "Snap Window",
      "group": "Pitch",
      "type": "float",
      "unit": "cents",
      "min": 10.0,
      "max": 80.0,
      "defaultByStyle": { "carnatic": 25.0, "hindustani": 45.0 },
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "Attractor radius in cents where pull begins."
    },
    {
      "id": "pitch.glide_time_ms",
      "label": "Glide Time",
      "group": "Pitch",
      "type": "float",
      "unit": "ms",
      "min": 0.0,
      "max": 600.0,
      "defaultByStyle": { "carnatic": 80.0, "hindustani": 220.0 },
      "uiDefaultNormByStyle": { "carnatic": 0.52, "hindustani": 0.66 },
      "scaling": { "type": "log", "min": 10.0, "max": 600.0, "zeroMeansOff": true },
      "automatable": true,
      "notes": "Transition curve time constant for meend/jaru assist. 0 disables."
    },
    {
      "id": "pitch.glide_curve",
      "label": "Glide Curve",
      "group": "Pitch",
      "type": "enum",
      "unit": "none",
      "default": "sigmoid",
      "values": ["linear", "exp", "sigmoid"],
      "scaling": { "type": "discrete", "values": ["linear", "exp", "sigmoid"] },
      "automatable": true,
      "notes": "Sigmoid recommended for natural phrase curves."
    },
    {
      "id": "orn.mode",
      "label": "Ornament Mode",
      "group": "Ornaments",
      "type": "enum",
      "unit": "none",
      "default": "auto",
      "values": ["auto", "manual", "off"],
      "scaling": { "type": "discrete", "values": ["auto", "manual", "off"] },
      "automatable": true,
      "notes": "Auto selects ornament by gesture heuristics and style profile."
    },
    {
      "id": "orn.andolan_depth_cents",
      "label": "Andolan Depth",
      "group": "Ornaments",
      "type": "float",
      "unit": "cents",
      "min": 0.0,
      "max": 60.0,
      "defaultByStyle": { "carnatic": 5.0, "hindustani": 25.0 },
      "scaling": { "type": "pow", "power": 1.8, "range": 60.0 },
      "automatable": true,
      "notes": "Slow oscillation depth; Hindustani-centric."
    },
    {
      "id": "orn.andolan_rate_hz",
      "label": "Andolan Rate",
      "group": "Ornaments",
      "type": "float",
      "unit": "hzRate",
      "min": 0.2,
      "max": 3.0,
      "defaultByStyle": { "carnatic": 1.0, "hindustani": 1.2 },
      "scaling": { "type": "log", "min": 0.2, "max": 3.0 },
      "automatable": true,
      "notes": "Low-frequency oscillation rate."
    },
    {
      "id": "orn.andolan_asym",
      "label": "Andolan Asymmetry",
      "group": "Ornaments",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "defaultByStyle": { "carnatic": 0.2, "hindustani": 0.6 },
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "0=symmetric, 1=mostly below the note."
    },
    {
      "id": "orn.kampita_intensity",
      "label": "Kampita Intensity",
      "group": "Ornaments",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "defaultByStyle": { "carnatic": 0.65, "hindustani": 0.15 },
      "scaling": { "type": "pow", "power": 2.0 },
      "automatable": true,
      "notes": "Anchored oscillation intensity; should not behave like generic vibrato."
    },
    {
      "id": "orn.kampita_rate_hz",
      "label": "Kampita Speed",
      "group": "Ornaments",
      "type": "float",
      "unit": "hzRate",
      "min": 4.0,
      "max": 11.0,
      "defaultByStyle": { "carnatic": 7.5, "hindustani": 6.0 },
      "scaling": { "type": "log", "min": 4.0, "max": 11.0 },
      "automatable": true,
      "notes": "Cycle rate for anchored gamaka trajectory."
    },
    {
      "id": "orn.landing_emphasis",
      "label": "Landing Emphasis",
      "group": "Ornaments",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "defaultByStyle": { "carnatic": 0.70, "hindustani": 0.40 },
      "scaling": { "type": "pow", "power": 2.0 },
      "automatable": true,
      "notes": "Strength of stabilizing at swara centers after motion."
    },
    {
      "id": "timbre.brightness",
      "label": "Brightness",
      "group": "Timbre",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.45,
      "scaling": { "type": "pow", "power": 1.4 },
      "automatable": true,
      "notes": "Maps to oscillator edge/body mix and filter cutoff."
    },
    {
      "id": "filter.cutoff_hz",
      "label": "Cutoff",
      "group": "Filter",
      "type": "float",
      "unit": "hz",
      "min": 300.0,
      "max": 6000.0,
      "default": 1500.0,
      "scaling": { "type": "log", "min": 300.0, "max": 6000.0 },
      "automatable": true,
      "notes": "If separate control is exposed; otherwise derive from timbre.brightness."
    },
    {
      "id": "filter.resonance_q",
      "label": "Resonance",
      "group": "Filter",
      "type": "float",
      "unit": "q",
      "min": 0.2,
      "max": 1.2,
      "default": 0.6,
      "scaling": { "type": "pow", "power": 2.4, "min": 0.2, "max": 1.2 },
      "automatable": true,
      "notes": "Apply safety clamp at high cutoff to avoid whistling."
    },
    {
      "id": "filter.keytrack_pct",
      "label": "Key Tracking",
      "group": "Filter",
      "type": "float",
      "unit": "percent",
      "min": 0.0,
      "max": 40.0,
      "default": 15.0,
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "Keep modest to avoid timbre pumping during fast kampita."
    },
    {
      "id": "timbre.warmth",
      "label": "Warmth",
      "group": "Timbre",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.20,
      "scaling": { "type": "pow", "power": 2.0 },
      "automatable": true,
      "notes": "Soft saturation amount; keep subtle to preserve pitch clarity."
    },
    {
      "id": "osc.edge_body_mix",
      "label": "Edge ↔ Body",
      "group": "Osc",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.45,
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "0=body-heavy (tri/sine), 1=edge-heavy (saw/wavetable)."
    },
    {
      "id": "osc.sub_mix",
      "label": "Sub",
      "group": "Osc",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.08,
      "scaling": { "type": "pow", "power": 1.8 },
      "automatable": true,
      "notes": "Sine -1 octave; keep low to avoid mud with drone."
    },
    {
      "id": "noise.mix",
      "label": "Air/Noise",
      "group": "Noise",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.10,
      "scaling": { "type": "pow", "power": 1.5 },
      "automatable": true,
      "notes": "Filtered noise for texture; implement band/high-pass internally."
    },
    {
      "id": "amp.attack_ms",
      "label": "Attack",
      "group": "Amp",
      "type": "float",
      "unit": "ms",
      "min": 1.0,
      "max": 80.0,
      "defaultByStyle": { "carnatic": 10.0, "hindustani": 14.0 },
      "scaling": { "type": "log", "min": 1.0, "max": 80.0 },
      "automatable": true,
      "notes": "Prevent clicks using minimum smoothing."
    },
    {
      "id": "amp.sustain",
      "label": "Sustain",
      "group": "Amp",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "defaultByStyle": { "carnatic": 0.85, "hindustani": 0.90 },
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "High sustain typical for shruti synth."
    },
    {
      "id": "amp.release_ms",
      "label": "Release",
      "group": "Amp",
      "type": "float",
      "unit": "ms",
      "min": 30.0,
      "max": 1200.0,
      "defaultByStyle": { "carnatic": 300.0, "hindustani": 450.0 },
      "scaling": { "type": "log", "min": 30.0, "max": 1200.0 },
      "automatable": true,
      "notes": "Hindustani generally benefits from longer release."
    },
    {
      "id": "amp.legato",
      "label": "Legato",
      "group": "Amp",
      "type": "bool",
      "unit": "none",
      "default": true,
      "scaling": { "type": "discrete", "values": [false, true] },
      "automatable": true,
      "notes": "If enabled, avoid re-attack on swara change."
    },
    {
      "id": "amp.retrig_mode",
      "label": "Retrigger",
      "group": "Amp",
      "type": "enum",
      "unit": "none",
      "default": "gesture",
      "values": ["off", "on", "gesture"],
      "scaling": { "type": "discrete", "values": ["off", "on", "gesture"] },
      "automatable": true,
      "notes": "Gesture = retrigger only on explicit tap/flick."
    },
    {
      "id": "drone.enabled",
      "label": "Drone",
      "group": "Drone",
      "type": "bool",
      "unit": "none",
      "default": true,
      "scaling": { "type": "discrete", "values": [false, true] },
      "automatable": true,
      "notes": "Quick mute should be accessible."
    },
    {
      "id": "drone.pattern",
      "label": "Drone Pattern",
      "group": "Drone",
      "type": "enum",
      "unit": "none",
      "default": "S_P_S_S",
      "values": ["S_P_S_S", "S_M_S_S", "custom"],
      "scaling": { "type": "discrete", "values": ["S_P_S_S", "S_M_S_S", "custom"] },
      "automatable": false,
      "notes": "Encodes Sa–Pa–Sa–Sa etc.; custom uses user-defined note list."
    },
    {
      "id": "drone.gain",
      "label": "Drone Level",
      "group": "Drone",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.65,
      "scaling": { "type": "pow", "power": 1.6 },
      "automatable": true,
      "notes": "Exponential mapping feels natural for loudness."
    },
    {
      "id": "drone.brightness",
      "label": "Drone Brightness",
      "group": "Drone",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.50,
      "scaling": { "type": "linear" },
      "automatable": true,
      "notes": "Harmonic tilt/EQ of drone."
    },
    {
      "id": "res.lock_amount",
      "label": "Resonance Lock",
      "group": "Resonance",
      "type": "float",
      "unit": "norm",
      "min": 0.0,
      "max": 1.0,
      "default": 0.25,
      "scaling": { "type": "pow", "power": 2.0 },
      "automatable": true,
      "notes": "Sympathetic resonance mix-in; keep subtle by default."
    },
    {
      "id": "res.lock_decay_ms",
      "label": "Resonance Decay",
      "group": "Resonance",
      "type": "float",
      "unit": "ms",
      "min": 50.0,
      "max": 1200.0,
      "default": 350.0,
      "scaling": { "type": "log", "min": 50.0, "max": 1200.0 },
      "automatable": true,
      "notes": "How long sympathetic resonance rings; optional for MVP."
    },
    {
      "id": "midi.mpe_enabled",
      "label": "MPE",
      "group": "MIDI",
      "type": "bool",
      "unit": "none",
      "default": true,
      "scaling": { "type": "discrete", "values": [false, true] },
      "automatable": false,
      "notes": "Enables MPE-style channel allocation for microtonal polyphony."
    },
    {
      "id": "midi.pb_range_semitones",
      "label": "Pitch Bend Range",
      "group": "MIDI",
      "type": "int",
      "unit": "semitones",
      "min": 2,
      "max": 24,
      "default": 12,
      "scaling": { "type": "discrete", "values": [2, 12, 24] },
      "automatable": false,
      "notes": "Must match target synth for correct replay; include in MIDI export metadata."
    },
    {
      "id": "midi.pb_send_rate_hz",
      "label": "PB Update Rate",
      "group": "MIDI",
      "type": "float",
      "unit": "hzRate",
      "min": 30.0,
      "max": 250.0,
      "default": 120.0,
      "scaling": { "type": "linear" },
      "automatable": false,
      "notes": "Throttle pitch bend updates to reduce bandwidth/jitter."
    }
  ],
  "presets": [
    {
      "id": "preset.shruti_clean",
      "name": "Shruti Clean",
      "values": {
        "timbre.brightness": 0.40,
        "filter.resonance_q": 0.30,
        "timbre.warmth": 0.15,
        "noise.mix": 0.05,
        "osc.edge_body_mix": 0.40,
        "osc.sub_mix": 0.06,
        "amp.attack_ms": 12.0,
        "amp.sustain": 0.88,
        "amp.release_ms": 350.0,
        "pitch.quantize_mode": "soft",
        "pitch.glide_curve": "sigmoid",
        "drone.enabled": true,
        "drone.pattern": "S_P_S_S",
        "drone.gain": 0.65,
        "res.lock_amount": 0.25
      }
    },
    {
      "id": "preset.shruti_bright",
      "name": "Shruti Bright",
      "values": {
        "timbre.brightness": 0.70,
        "filter.resonance_q": 0.35,
        "timbre.warmth": 0.10,
        "noise.mix": 0.10,
        "osc.edge_body_mix": 0.70,
        "osc.sub_mix": 0.04,
        "amp.attack_ms": 8.0,
        "amp.sustain": 0.85,
        "amp.release_ms": 280.0,
        "drone.gain": 0.60,
        "res.lock_amount": 0.20
      }
    },
    {
      "id": "preset.shruti_warm",
      "name": "Shruti Warm",
      "values": {
        "timbre.brightness": 0.45,
        "filter.resonance_q": 0.32,
        "timbre.warmth": 0.35,
        "noise.mix": 0.08,
        "osc.edge_body_mix": 0.45,
        "osc.sub_mix": 0.10,
        "amp.attack_ms": 15.0,
        "amp.sustain": 0.90,
        "amp.release_ms": 450.0,
        "drone.gain": 0.68,
        "res.lock_amount": 0.30
      }
    },
    {
      "id": "preset.shruti_air",
      "name": "Shruti Air",
      "values": {
        "timbre.brightness": 0.50,
        "filter.resonance_q": 0.28,
        "timbre.warmth": 0.12,
        "noise.mix": 0.30,
        "osc.edge_body_mix": 0.35,
        "osc.sub_mix": 0.05,
        "amp.attack_ms": 18.0,
        "amp.sustain": 0.92,
        "amp.release_ms": 500.0,
        "drone.gain": 0.62,
        "res.lock_amount": 0.22
      }
    }
  ]
}
```

---

## 18. Action Items / Next Steps

1) Implement shared core engine (C++/Rust recommended) + platform wrappers
2) Build fretless lane + pitch trajectory engine (soft snap + glide)
3) Implement generic shruti synth voice + drone + resonance
4) Implement practice mode overlays and heuristics
5) Add tala runtime + cue synthesis + cueStyle loader
6) Add MIDI/MPE + export

---

## 19. Notes

- Avoid Western keyboard metaphors and beat grids by default.
- Practice mode can reveal more structure but should remain ear-led.
- Export must preserve pitch via PB/MPE; plain MIDI note export loses shruti.

