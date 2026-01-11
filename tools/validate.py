#!/usr/bin/env python3
"""
tools/validate.py

Validates JSON files against project schemas and performs semantic checks.

Usage:
  python3 tools/validate.py --schemas ./schemas --inputs ./data

Notes:
- Requires: jsonschema (pip install jsonschema)
- Semantic checks implemented here go beyond JSON Schema:
  - Tala: sum(groups.length) == cycle.matraCount, marker positions in range
  - Raga: aroha/avaroha swaras exist in scale.swaras
  - CueStyle: markerMap families exist
"""
import argparse, json, os, sys
from typing import Dict, Any, List

try:
    import jsonschema
except ImportError:
    print("Missing dependency: jsonschema. Install with: pip install jsonschema", file=sys.stderr)
    sys.exit(2)

SCHEMA_FILES = {
  "raga.profile": "raga.profile.schema.json",
  "tala.definition": "tala.definition.schema.json",
  "tala.cueStyle": "tala.cueStyle.schema.json",
  "synth.parameterManifest": "synth.parameterManifest.schema.json",
}

def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def semantic_checks(doc: Dict[str, Any], path: str) -> List[str]:
    errs: List[str] = []
    schema = doc.get("schema")
    if schema == "tala.definition":
        matra = doc.get("cycle", {}).get("matraCount")
        groups = doc.get("groups", [])
        if isinstance(matra, int) and groups:
            s = sum(g.get("length", 0) for g in groups if isinstance(g, dict))
            if s != matra:
                errs.append(f"tala groups length sum {s} != matraCount {matra}")
        for m in doc.get("markers", []) or []:
            pos = m.get("position")
            if isinstance(matra, int) and isinstance(pos, int) and not (1 <= pos <= matra):
                errs.append(f"marker position out of range: {pos} (1..{matra})")
    elif schema == "raga.profile":
        swaras = {s.get("id") for s in (doc.get("scale", {}).get("swaras") or []) if isinstance(s, dict)}
        for seq_name in ("aroha", "avaroha"):
            seq = doc.get("scale", {}).get(seq_name)
            if isinstance(seq, list):
                for token in seq:
                    if token not in swaras:
                        # Allow S and S_ style tokens even if not declared; warn only
                        errs.append(f"{seq_name} references swara '{token}' not declared in scale.swaras")
    elif schema == "tala.cueStyle":
        for st in doc.get("styles", []) or []:
            fams = {f.get("id") for f in (st.get("families") or []) if isinstance(f, dict)}
            mmap = st.get("markerMap") or {}
            for k, v in mmap.items():
                fam = (v or {}).get("family")
                if fam and fam not in fams:
                    errs.append(f"style {st.get('id')} markerMap[{k}].family '{fam}' missing from families")
    return errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schemas", required=True, help="Path to schemas directory")
    ap.add_argument("--inputs", required=True, help="Directory containing json files")
    ap.add_argument("--fail-warnings", action="store_true", help="Treat warnings as errors")
    args = ap.parse_args()

    # Load schemas
    schemas: Dict[str, Any] = {}
    for sid, fname in SCHEMA_FILES.items():
        sp = os.path.join(args.schemas, fname)
        if os.path.exists(sp):
            schemas[sid] = load_json(sp)

    rc = 0
    for root, _, files in os.walk(args.inputs):
        for fn in files:
            if not fn.lower().endswith(".json"):
                continue
            p = os.path.join(root, fn)
            doc = load_json(p)
            sid = doc.get("schema")
            if sid in schemas:
                try:
                    jsonschema.validate(instance=doc, schema=schemas[sid])
                except jsonschema.ValidationError as e:
                    print(f"[ERROR] {p}: schema validation failed: {e.message}")
                    rc = 1
                    continue

                sem = semantic_checks(doc, p)
                if sem:
                    for msg in sem:
                        print(f"[WARN]  {p}: {msg}")
                    if args.fail_warnings:
                        rc = 1
            else:
                print(f"[SKIP]  {p}: unknown schema '{sid}' (no validator)")
    sys.exit(rc)

if __name__ == "__main__":
    main()
