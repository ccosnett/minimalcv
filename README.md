# minimalcv

Tiny Python CLI. Simple YAML in; PDF out.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Use

```bash
python minimalcv.py example.yaml dist/cv.pdf
```

## YAML shape

```yaml
name: Your Name
title: Your Title
contact:
  - email@example.com
  - github.com/you
summary: One short paragraph.
sections:
  - title: Experience
    items:
      - Did the thing
      - Did the next thing
  - title: Skills
    items:
      - Python
      - APIs
```

Only a few fields. No templates. No HTML. No CSS. Just text layout.
