# JSON Schema Versioning Rules (Rāga / Tāla / CueStyle / Parameter Manifest)

This document defines **backward/forward compatibility and versioning policies** for all JSON-based data models in this project.

## 1. General Principles

### 1.1 Semantic Versioning for Schemas
Each schema MUST declare:
- `schema`: stable schema identifier string (e.g., `"raga.profile"`, `"tala.definition"`)
- `schemaVersion`: integer schema version (monotonic)
- `contentVersion`: optional integer for content/preset revisions within the same schema version

**Rule:** Schema changes are versioned by `schemaVersion` (integer).  
Content/preset updates that do not change structure use `contentVersion`.

### 1.2 Compatibility Targets
- **Backward compatible reader:** Newer app versions MUST read older schema versions (within supported window).
- **Forward compatibility:** Older app versions are NOT required to read newer schema versions, but should fail gracefully.

### 1.3 Deprecation Policy
- Fields are **never removed immediately**.
- A field is first deprecated, then ignored, then removed in a later schemaVersion.
- Deprecations must include a `deprecatedFields` list at top-level (optional) to aid tooling.

### 1.4 Unknown Fields
All parsers MUST:
- Ignore unknown fields
- Preserve unknown fields on round-trip edit when possible (editor tools), to avoid data loss

### 1.5 Required vs Optional Fields
- Required fields MUST be minimal and stable.
- New fields MUST be optional by default.
- If a new field is required logically, introduce it as optional with a default behavior for at least one schemaVersion before making it required.

### 1.6 Units and Normalization
- All frequency in Hz, time in ms, pitch in cents or ratios.
- Any field that can be interpreted ambiguously must include an explicit unit or be placed under a `units` section.

---

## 2. Supported Schemas

### 2.1 Rāga Profile
**Schema ID:** `raga.profile`  
**Purpose:** Defines swaras, intonation targets, grammar, ornament defaults, and drone hints.

**Required top-level fields (v1):**
- `schema`, `schemaVersion`
- `id`, `name`, `system` (`carnatic|hindustani`)
- `tonic` (Sa reference)
- `scale` (aroha/avaroha + swara list)
- `intonation` (targets + tolerance)
- `performanceDefaults` (style profile, ornaments)
- `rules` (optional in v1; recommended)

**Versioning rules:**
- **v1 → v2 compatible additions** may include:
  - richer contextual intonation clauses
  - phrase templates / prayoga models
  - multiple intonation layers (student/pro)
- **Breaking changes** require `schemaVersion++`:
  - renaming `scale.aroha`/`avaroha`
  - changing swara identifiers
  - changing intonation representation semantics (ratios vs cents format)

**Migration guidance:**
- Always support reading both `intonation.targets[].ratio` and `intonation.targets[].cents` if present.
- Prefer `ratio` when both exist, using cents as computed cache.

---

### 2.2 Tāla Definition
**Schema ID:** `tala.definition`  
**Purpose:** Cycle structure, groupings (anga/vibhag), markers (sam/arudi/tali/khali), and render hints.

**Required top-level fields (v1):**
- `schema`, `schemaVersion`
- `id`, `name`, `system`
- `cycle.matraCount`, `cycle.pulseUnit`
- `groups[]` (sum lengths must equal matraCount)
- `markers[]` (positions within 1..N)
- Optional system blocks: `carnatic`, `hindustani`
- `renderHints` (optional)

**Versioning rules:**
- New marker types must be additive and optional.
- Changes to position indexing (1-based vs 0-based) are **breaking** → new schemaVersion with explicit `positionBase`.
- If adding subdivisions (layakari overlays), add a new optional `overlays[]` section rather than modifying `cycle`.

---

### 2.3 CueStyle Presets (Tāla Cue Synthesis)
**Schema ID:** `tala.cueStyle`  
**Purpose:** Declarative cue synthesis parameters (modal sets, envelopes, filters, mappings).

**Required top-level fields (v1):**
- `schema`, `schemaVersion`
- `styles[]` each with:
  - `id`, `name`
  - `post` (bus filters/limiter/normalize)
  - `families[]` (sam/tali/khali families)
  - `markerMap` (maps markerType → family + multipliers)

**Versioning rules:**
- New synthesis blocks (e.g., sample-based cues) must be introduced under a new optional `engine` object:
  - `engine.type`: `modal|sample|hybrid`
  - keep `modal` as default for v1 compatibility
- Any change that modifies interpretation of `modes[].weight` (linear vs dB) is breaking → new schemaVersion.

---

### 2.4 Parameter Manifest (Synth Parameters)
**Schema ID:** `synth.parameterManifest`  
**Purpose:** Single source of truth for automatable parameters, UI scaling, defaults, and presets.

**Required top-level fields (v1):**
- `schema`, `schemaVersion`
- `product`
- `units`
- `parameters[]` with `id`, `type`, `min/max/default` (as applicable)
- `presets[]` optional

**Versioning rules:**
- Parameter `id` strings are **API**: never change once published.
- If a parameter must be replaced, mark old as deprecated and introduce a new `id`.
- Preset content changes should use `contentVersion` without bumping schemaVersion.

---

## 3. Reader Support Window

Recommended policy:
- App supports reading `schemaVersion` in `[current-2, current]`.
- Writing defaults to `schemaVersion=current`.
- Provide an **export as older version** option for interoperability where feasible.

---

## 4. Validation & Tooling Requirements

### 4.1 Validation
Every JSON file must pass:
- JSON schema validation (generated from these rules)
- Semantic validation:
  - Rāga: all swaras referenced in aroha/avaroha exist
  - Tāla: group lengths sum to matraCount; markers in range
  - CueStyle: family ids exist; markerMap references valid families
  - Manifest: defaults within bounds; scaling definitions valid

### 4.2 Migration
Maintain a `migrations/` folder (optional) with:
- `raga_v1_to_v2.py`
- `tala_v1_to_v2.py`, etc.
Migration scripts MUST be deterministic and idempotent.

---

## 5. File Header Example

Each JSON file should begin like:

```json
{
  "schema": "tala.cueStyle",
  "schemaVersion": 1,
  "contentVersion": 3,
  "id": "soft_tabla_pack_01",
  "...": "..."
}
```

---

## 6. Change Classification Cheatsheet

### Additive (no schema bump)
- Add optional field
- Add new preset
- Add new style profile
- Add new marker mapping (if optional)

### Breaking (schemaVersion++)
- Rename/remove fields
- Change units or interpretation of numeric fields
- Change indexing conventions
- Change required-field set
- Change meaning of enumerations (existing values)



## 7. Canonical Schema IDs Used by Validators

- `raga.profile`
- `tala.definition`
- `tala.cueStyle`
- `synth.parameterManifest`
