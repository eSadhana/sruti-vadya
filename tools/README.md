# Tools

## validate.py
Validate JSON content against project schemas plus semantic checks.

### Install
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r tools/requirements.txt
```

### Run
```bash
python tools/validate.py --schemas ./schemas --inputs ./data
```

### CI mode
```bash
python tools/validate.py --schemas ./schemas --inputs ./data --fail-warnings
```
