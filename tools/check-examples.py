# Usage: python3 tools/check-examples.py   (needs the jsonschema package)
# Checks that every example validates against its JSON Schema and that every invalid example is rejected, and that the
# previousCredential links of the provenance examples are the RFC 8785 digests of the credentials before them.
import glob
import hashlib
import json
import pathlib
import sys

from jsonschema import Draft202012Validator, FormatChecker

root = pathlib.Path(__file__).resolve().parent.parent
failures = []


def validator(schema):
    return Draft202012Validator(json.loads((root / schema).read_text()), format_checker=FormatChecker())


def digest(credential):
    canonical = json.dumps(credential, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


provenance, role = validator("provenance/v1.schema.json"), validator("role/v1.schema.json")
chain = []
for name in sorted(glob.glob(str(root / "examples/provenance/*.json"))):
    credential = json.loads(pathlib.Path(name).read_text())
    chain.append(credential)
    for error in provenance.iter_errors(credential):
        failures.append(f"{name}: {error.message[:100]}")
for name in sorted(glob.glob(str(root / "examples/rejected/*.json"))):
    for error in provenance.iter_errors(json.loads(pathlib.Path(name).read_text())):
        failures.append(f"{name}: {error.message[:100]}")
for name in sorted(glob.glob(str(root / "examples/rejected/*.json"))):
    for error in provenance.iter_errors(json.loads(pathlib.Path(name).read_text())):
        failures.append(f"{name}: {error.message[:100]}")
for name in sorted(glob.glob(str(root / "examples/role/*/*.json"))):
    for error in role.iter_errors(json.loads(pathlib.Path(name).read_text())):
        failures.append(f"{name}: {error.message[:100]}")
for name in sorted(glob.glob(str(root / "provenance/examples/invalid/*.json"))):
    if not list(provenance.iter_errors(json.loads(pathlib.Path(name).read_text()))):
        failures.append(f"{name}: the schema accepts an invalid example")
for before, after in zip(chain, chain[1:]):
    link = after["credentialSubject"]["previousCredential"]
    if link["id"] != before["id"] or link["credentialDigest"] != digest(before):
        failures.append(f"{after['id']}: previousCredential is not {before['id']} by its digest")

print("\n".join(failures) or "all examples are as expected")
sys.exit(1 if failures else 0)
