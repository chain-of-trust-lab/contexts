# End-to-end example

This is one consistent scenario with every credential of the Verifiable identity chain, for the repository
[chain-of-trust-lab/app-verified](https://github.com/chain-of-trust-lab/app-verified). It has two parts:

1. The Chain of Authority. The organization and the repository give each actor its role, as `04.bootstrap` does. The
   role credentials are in [`role/`](role).
2. The Chain of Provenance. One run of the Delivery Pipeline builds, tests and publishes one commit, then authorizes and
   releases its deployment. The build compiles the code and runs the unit tests. The credentials are in
   [`provenance/`](provenance). The agent that holds a step's role issues that step's credential and sends it to the
   repository agent, which holds the Release Custodian role.

The data comes from a real run of the Delivery Pipeline of app-verified on the proof-of-concept infrastructure of the
thesis, which is torn down after the evaluation. Every credential is signed with `Ed25519Signature2018` and verifies
with the JSON-LD code of ACA-Py 1.6.2. The DIDs are on the ledger of that infrastructure, not on a public one.

## Agents and role credentials

The organization, `did:sov:rZs7hCpxcm3x6hhwfJjLm`, issues one role credential to the repository and one to each actor,
in [`role/organization/`](role/organization). The one to an actor has no `scope`. The repository,
`did:sov:9PutPmCrHtdcqkmKTc5cWd`, issues a second one to each actor, in [`role/repository/`](role/repository), with the
scope `https://github.com/chain-of-trust-lab/app-verified`. A verifier accepts an actor only with both.

```
Organization ──────────────────────────────▶ actor   (role/organization/02 to 07)
     │
     └─▶ Repository ───────────────────────▶ actor   (role/repository/02 to 07)
         (role/organization/01)
```

| Credentials | Agent | DID | Actor type | Role | Issues |
| --- | --- | --- | --- | --- | --- |
| [org 01](role/organization/01-repository.json) | repository | `did:sov:9PutPmCrHtdcqkmKTc5cWd` | Service | ReleaseCustodian | the actors' second credentials, holds the run |
| [org 02](role/organization/02-maintainer.json), [repo 02](role/repository/02-maintainer.json) | maintainer | `did:sov:WuAZncfGkWM1Qqy8XiGQtY` | Human | AuthorizedMaintainer | 01 |
| [org 03](role/organization/03-gatekeeper.json), [repo 03](role/repository/03-gatekeeper.json) | gatekeeper | `did:sov:VHeHgcDoHQ55d929swxCtd` | Human | Gatekeeper | 08 |
| [org 04](role/organization/04-build.json), [repo 04](role/repository/04-build.json) | build | `did:sov:VYd5Nujdy5fsV7pXR8Xiht` | Service | Builder | 02, 05 |
| [org 05](role/organization/05-test.json), [repo 05](role/repository/05-test.json) | test | `did:sov:PSKiXExnf95ofMeXJrLQek` | Service | Tester | 03, 06 |
| [org 06](role/organization/06-publish.json), [repo 06](role/repository/06-publish.json) | publish | `did:sov:43DXFuCpU48Hd6xe1kiJ3j` | Service | Publisher | 04, 07 |
| [org 07](role/organization/07-deploy.json), [repo 07](role/repository/07-deploy.json) | deploy | `did:sov:NHSgiYMf5gcQ6akNr4nq3d` | Service | Deployer | 09 |

## The pipeline run

The example is run [52015041293](https://github.com/chain-of-trust-lab/app-verified/actions/runs/52015041293/attempts/1),
attempt 1, of `.github/workflows/pipeline.yml`, on 2026-12-26. The commit `b8035eb97d9c…` gives the version
`1.0.17`.

| # | Credential | Time (UTC) | Issuer | Artifact | Added fields |
| --- | --- | --- | --- | --- | --- |
| [01](provenance/01-commit.json) | SourceCommitted | 22:03:49 | maintainer | commit | none |
| [02](provenance/02-build-package.json) | PackageBuilt | 22:05:35 | build | package | inputs: the commit |
| [03](provenance/03-test-package.json) | PackageTested | 22:06:05 | test | package | test: Passed, report |
| [04](provenance/04-publish-package.json) | PackagePublished | 22:06:50 | publish | package | GitHub Packages |
| [05](provenance/05-build-image.json) | ImageBuilt | 22:07:39 | build | image | inputs: the package |
| [06](provenance/06-test-image.json) | ImageTested | 22:08:23 | test | image | test: Passed, report |
| [07](provenance/07-publish-image.json) | ImagePublished | 22:09:13 | publish | image | ghcr.io |
| [08](provenance/08-authorize.json) | DeploymentAuthorized | 22:10:33 | gatekeeper | image | Approved for Production |
| [09](provenance/09-release.json) | DeploymentReleased | 22:11:42 | deploy | image | Deployment/app-verified in Production |

The artifacts are these:

| Artifact | `id` |
| --- | --- |
| commit | `urn:git:sha1:b8035eb97d9c…` |
| package | `pkg:maven/com.github.chain-of-trust-lab/app-verified@1.0.17` |
| image | `ghcr.io/chain-of-trust-lab/app-verified:1.0.17` |

## What fits together

- Each provenance credential's `issuer` is the `credentialSubject.id` of both role credentials for that step. The
  `scope` of the repository's one equals `pipeline.repository`. The repository's own credential from the
  organization has the same scope. The role credentials are dated before the run.
- Each `previousCredential.credentialDigest` is the sha256 of the RFC 8785 canonical JSON of the credential before it,
  including its proof. A change to any credential breaks the next link.
- The `inputs` of the package is the commit's artifact. The `inputs` of the image is the package's artifact. From the publish steps on, each credential carries the `registry` and `location` of the one before, and the Deployment released credential carries the `decision` and `environment` of the Deployment authorized one.
- Every credential passes its JSON Schema, [role](https://chain-of-trust-lab.github.io/contexts/role/v1.schema.json) or
  [provenance](https://chain-of-trust-lab.github.io/contexts/provenance/v1.schema.json). Every signature verifies with
  the JSON-LD code of ACA-Py 1.6.2.

## A rejected commit

[`rejected/01-reject.json`](rejected/01-reject.json) is a SourceRejected credential, the only credential of a run whose
commit the maintainer rejected. It is not part of the run above and is not signed.

## A rejected commit

[`rejected/01-reject.json`](rejected/01-reject.json) is a SourceRejected credential, the only credential of a run whose
commit the maintainer rejected. It is not part of the run above and is not signed.

The invalid provenance credentials that the schema rejects are in
[`../provenance/examples/invalid`](../provenance/examples/invalid).
