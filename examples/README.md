# End-to-end example

This is one consistent scenario with every credential of the Verifiable identity chain, for the repository
[chain-of-trust-lab/app-verified](https://github.com/chain-of-trust-lab/app-verified). It has two parts:

1. The Chain of Authority. The organization and the repository give each actor its role, as `04.bootstrap` does. The
   role credentials are in [`role/`](role).
2. The Chain of Provenance. One run of the Delivery Pipeline builds, tests, publishes, approves and deploys one commit.
   The build compiles the code and runs the unit tests. The credentials are in [`provenance/`](provenance). The agent
   that holds a step's role issues that step's credential and sends it to the repository agent, which holds the
   Release Custodian role.

The data is made up but consistent. The DIDs, digests, versions and dates fit together the way a real run produces
them. The credentials are really signed with `Ed25519Signature2018`, but with example keys. These DIDs are not on any
ledger.

## Agents and role credentials

The organization, `did:sov:BG9k9fegesHtGuGBr1v9mC`, issues one role credential to the repository and one to each actor,
in [`role/organization/`](role/organization). The one to an actor has no `scope`. The repository,
`did:sov:Ez3SB3U112Dde6jx81MnsY`, issues a second one to each actor, in [`role/repository/`](role/repository), with the
scope `https://github.com/chain-of-trust-lab/app-verified`. A verifier accepts an actor only with both.

```
Organization ──────────────────────────────▶ actor   (role/organization/02 to 07)
     │
     └─▶ Repository ───────────────────────▶ actor   (role/repository/02 to 07)
         (role/organization/01)
```

| Credentials | Agent | DID | Actor type | Role | Issues |
| --- | --- | --- | --- | --- | --- |
| [org 01](role/organization/01-repository.json) | repository | `did:sov:Ez3SB3U112Dde6jx81MnsY` | Service | ReleaseCustodian | the actors' second credentials, holds the run |
| [org 02](role/organization/02-maintainer.json), [repo 02](role/repository/02-maintainer.json) | maintainer | `did:sov:2L1F5ASHrxZ3coGVaDPeh4` | Human | AuthorizedMaintainer | 01 |
| [org 03](role/organization/03-gatekeeper.json), [repo 03](role/repository/03-gatekeeper.json) | gatekeeper | `did:sov:StAkHWgEdkANmqfc5K1TeD` | Human | Gatekeeper | 08 |
| [org 04](role/organization/04-build.json), [repo 04](role/repository/04-build.json) | build | `did:sov:C6CwjjRb6dPo5eA5NBKeTr` | Service | Builder | 02, 05 |
| [org 05](role/organization/05-test.json), [repo 05](role/repository/05-test.json) | test | `did:sov:VVbMKJiviz6xDx1Vhxen6J` | Service | Tester | 03, 06 |
| [org 06](role/organization/06-publish.json), [repo 06](role/repository/06-publish.json) | publish | `did:sov:7YuuDKUxHu6tPZKWwGjckm` | Service | Publisher | 04, 07 |
| [org 07](role/organization/07-deploy.json), [repo 07](role/repository/07-deploy.json) | deploy | `did:sov:9SN5upHfEPHLUsj15PfscB` | Service | Deployer | 09 |

## The pipeline run

The example is run [19482736105](https://github.com/chain-of-trust-lab/app-verified/actions/runs/19482736105/attempts/1),
attempt 1, of `.github/workflows/pipeline.yml`, on 19 Nov 2026. The commit `32f62178379e…` gives the version
`0.0.1-32f62178379e`.

| # | Credential | Time (UTC) | Issuer | Subject | Step fields |
| --- | --- | --- | --- | --- | --- |
| [01](provenance/01-commit.json) | SourceCommittedCredential | 09:14:22 | maintainer | commit | none |
| [02](provenance/02-build-package.json) | PackageBuiltCredential | 09:18:31 | build | package | inputs: the commit, SBOM, unit-test report |
| [03](provenance/03-test-package.json) | PackageTestedCredential | 09:20:05 | test | package | result Passed, report |
| [04](provenance/04-publish-package.json) | PackagePublishedCredential | 09:21:40 | publish | package | GitHub Packages |
| [05](provenance/05-build-image.json) | ImageBuiltCredential | 09:24:12 | build | image | inputs: the package |
| [06](provenance/06-test-image.json) | ImageTestedCredential | 09:26:57 | test | image | result Passed, report |
| [07](provenance/07-publish-image.json) | ImagePublishedCredential | 09:28:19 | publish | image | ghcr.io |
| [08](provenance/08-approve.json) | ImageApprovedCredential | 10:02:44 | gatekeeper | image | Approved for Production |
| [09](provenance/09-deploy.json) | ImageDeployedCredential | 10:05:10 | deploy | image | Production |

The artifacts are these:

| Subject | `id` | `name` |
| --- | --- | --- |
| commit | `urn:git:sha1:32f62178379e…` | `https://github.com/chain-of-trust-lab/app-verified` |
| package | `urn:sha256:0517e61b0f0a…` | `pkg:maven/com.github.chain-of-trust-lab/app-verified@0.0.1-32f62178379e` |
| image | `urn:sha256:2a1ec909d4c8…` | `ghcr.io/chain-of-trust-lab/app-verified:0.0.1-32f62178379e` |

## What fits together

- Each provenance credential's `issuer` is the `credentialSubject.id` of both role credentials for that step. The
  `scope` of the repository's one equals `pipelineRun.repository`. The repository's own credential from the
  organization has the same scope. The role credentials are dated before the run.
- Each `previousCredential.credentialDigest` is the sha256 of the RFC 8785 canonical JSON of the credential before it,
  including its proof. A change to any credential breaks the next link.
- The `inputs` of the package is the commit's subject. The `inputs` of the image is the package's subject.
- Every credential passes its JSON Schema, [role](https://chain-of-trust-lab.github.io/contexts/role/v1.schema.json) or
  [provenance](https://chain-of-trust-lab.github.io/contexts/provenance/v1.schema.json). Every signature verifies with
  the JSON-LD code of ACA-Py 1.6.2.

The invalid provenance credentials that the schema rejects are in
[`../provenance/examples/invalid`](../provenance/examples/invalid).
