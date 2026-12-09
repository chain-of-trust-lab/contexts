# ProvenanceCredential v1 examples

The signed examples, one of each type, are part of the end-to-end example in
[`examples/provenance`](../../examples/provenance). The role credentials of the agents that issue them are next to
them.

[`invalid/`](invalid) holds unsigned credentials that the
[JSON Schema](https://chain-of-trust-lab.github.io/contexts/provenance/v1.schema.json) rejects:

| File | Why the schema rejects it |
| --- | --- |
| [missing-previous-credential.json](invalid/missing-previous-credential.json) | It is a PackageBuiltCredential without `previousCredential`. |
| [wrong-artifact-type.json](invalid/wrong-artifact-type.json) | It is a PackageBuiltCredential whose subject is a DeployableImage. |
| [undefined-field.json](invalid/undefined-field.json) | It has a field that the context does not define. ACA-Py also refuses to sign it. |
| [unknown-result.json](invalid/unknown-result.json) | It has a `result` that is neither Passed nor Failed. |
| [inputs-on-test-step.json](invalid/inputs-on-test-step.json) | It has `inputs` on a PackageTestedCredential, but only build steps have them. |
