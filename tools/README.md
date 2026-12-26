# Tools

| File | What it does |
| --- | --- |
| `gen-schema.py` | Writes `provenance/v1.schema.json`. The schema is generated from the steps and fields in this file: change them here, not in the JSON. |
| `check-examples.py` | Checks the examples against the schemas, the invalid examples against their rejection and the `previousCredential` digests. Needs `pip install jsonschema`. |

`.github/workflows/check.yml` runs both on every push.
