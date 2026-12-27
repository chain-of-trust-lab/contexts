# Writes provenance/v1.schema.json. The schema is generated: edit the steps and fields below, then run this file.
import pathlib
import json
BASE="https://chain-of-trust-lab.github.io/contexts/provenance/v1"
OPT=["registry","location","reason","test","decision","environment","resource","deployedAt","containerImage"]
S=[ # subject type, name, issuer kind, role, title role, job id, job name, artifact type, required artifact fields, input type
 ("SourceCommitted","Source committed","Human","AuthorizedMaintainer","Authorized Maintainer","attest_commit_maintainer","Attest commit by maintainer","SourceRevision",["registry","location"],None),
 ("SourceRejected","Source rejected","Human","AuthorizedMaintainer","Authorized Maintainer","attest_commit_maintainer","Attest commit by maintainer","SourceRevision",["registry","location","reason"],None),
 ("PackageBuilt","Package built","Service","Builder","Builder","build_package","Build package","Package",[],"SourceRevision"),
 ("PackageTested","Package tested","Service","Tester","Tester","test_package","Test package","Package",["test"],None),
 ("PackagePublished","Package published","Service","Publisher","Publisher","publish_package","Publish package","Package",["registry","location"],None),
 ("ImageBuilt","Image built","Service","Builder","Builder","build_image","Build image","Image",[],"Package"),
 ("ImageTested","Image tested","Service","Tester","Tester","test_image","Test image","Image",["test"],None),
 ("ImagePublished","Image published","Service","Publisher","Publisher","publish_image","Publish image","Image",["registry","location"],None),
 ("DeploymentAuthorized","Deployment authorized","Human","Gatekeeper","Gatekeeper","authorize_deployment_gatekeeper","Authorize deployment by gatekeeper","Image",["registry","location","decision","environment"],None),
 ("DeploymentReleased","Deployment released","Service","Deployer","Deployer","deploy_image","Deploy image","Image",["registry","location","decision","environment","resource","deployedAt","containerImage"],None),
]
def forbid(names): return {"anyOf":[{"required":[n]} for n in names]}
FIRST=("SourceCommitted","SourceRejected")
allof=[]
for (t,name,kind,role,trole,jid,jname,at,req,inp) in S:
    subj={"properties":{
        "name":{"const":name},
        "issuerRoleCredential":{"properties":{"type":{"const":kind},"role":{"const":role},"title":{"const":f"{kind} - {trole}"}}},
        "artifact":{"properties":{"type":{"const":at}},"required":req,"not":forbid([o for o in OPT if o not in req])},
        "pipeline":{"properties":{"job":{"properties":{"id":{"const":jid},"name":{"const":jname}}}}}},
        "required":[]}
    if inp:
        subj["properties"]["inputs"]={"items":{"properties":{"type":{"const":inp}}}}
        subj["required"]+=["inputs"]
    else:
        subj["not"]={"required":["inputs"]}
    if t not in FIRST: subj["required"].append("previousCredential")
    else: subj["not"]={"anyOf":[{"required":["inputs"]},{"required":["previousCredential"]}]}
    allof.append({"if":{"$ref":"#/$defs/isType","properties":{"type":{"contains":{"const":t}}}},"then":{"properties":{"credentialSubject":subj}}})
schema={
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "$id":BASE+".schema.json",
 "title":"ProvenanceCredential v1",
 "description":"A W3C verifiable credential that records one pipeline step done to one artifact, linked to the run's previous credential. Terms: "+BASE+". This schema cannot check who issued a credential: the verifier checks the issuer's role credential.",
 "type":"object",
 "required":["@context","id","type","issuer","issuanceDate","credentialSchema","credentialSubject"],
 "properties":{
  "@context":{"type":"array","prefixItems":[{"const":"https://www.w3.org/2018/credentials/v1"},{"const":BASE+".jsonld"}],"minItems":2},
  "id":{"$ref":"#/$defs/credentialId"},
  "type":{"type":"array","allOf":[{"contains":{"const":"VerifiableCredential"}},{"contains":{"const":"ProvenanceCredential"}},{"contains":{"$ref":"#/$defs/stepCredentialType"},"minContains":1,"maxContains":1}]},
  "issuer":{"description":"The agent of the actor that did the step.","oneOf":[{"$ref":"#/$defs/did"},{"type":"object","required":["id"],"properties":{"id":{"$ref":"#/$defs/did"}}}]},
  "issuanceDate":{"type":"string","format":"date-time"},
  "credentialSchema":{"type":"object","required":["id","type"],"properties":{"id":{"const":BASE+".schema.json"},"type":{"const":"JsonSchemaValidator2018"}}},
  "credentialSubject":{
   "type":"object",
   "description":"The step that was done, the artifact it acted on, the pipeline run and job that did it, and the link to the previous credential.",
   "required":["issuerRoleCredential","name","artifact","pipeline"],
   "additionalProperties":False,
   "properties":{
    "issuerRoleCredential":{"type":"object","required":["type","role","title"],"additionalProperties":False,"properties":{
      "type":{"enum":["Human","Service"]},
      "role":{"enum":["AuthorizedMaintainer","Builder","Tester","Publisher","Gatekeeper","Deployer"]},
      "title":{"type":"string","minLength":1}}},
    "name":{"type":"string","minLength":1},
    "artifact":{"$ref":"#/$defs/artifact"},
    "inputs":{"description":"The artifacts the subject's artifact was built from.","type":"array","minItems":1,"items":{"$ref":"#/$defs/artifact"}},
    "pipeline":{"type":"object","required":["id","repository","location","attempt","job","workflow"],"additionalProperties":False,"properties":{
      "id":{"description":"The GitHub Actions run id.","type":"string","pattern":"^[0-9]+$"},
      "repository":{"$ref":"#/$defs/repository"},
      "location":{"description":"The URL of the run attempt.","type":"string","pattern":"^https://github\\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/actions/runs/[0-9]+/attempts/[0-9]+$"},
      "attempt":{"type":"string","pattern":"^[1-9][0-9]*$"},
      "job":{"type":"object","required":["id","name"],"additionalProperties":False,"properties":{"id":{"type":"string","pattern":"^[a-z][a-z0-9_]*$"},"name":{"type":"string","minLength":1}}},
      "workflow":{"type":"object","required":["filename","digest"],"additionalProperties":False,"properties":{
        "filename":{"type":"string","pattern":"^\\.github/workflows/[A-Za-z0-9_.-]+\\.ya?ml$"},
        "digest":{"$ref":"#/$defs/sha256"}}}}},
    "previousCredential":{"type":"object","required":["id","credentialDigest"],"additionalProperties":False,"properties":{
      "id":{"$ref":"#/$defs/credentialId"},
      "credentialDigest":{"description":"sha256 of the RFC 8785 (JCS) canonical JSON of the previous signed credential, proof included.","$ref":"#/$defs/sha256"}}}}}},
 "allOf":allof,
 "$defs":{
  "isType":{"required":["type"],"properties":{"type":{"type":"array"}}},
  "stepCredentialType":{"enum":[s[0] for s in S]},
  "did":{"type":"string","pattern":"^did:sov:[1-9A-HJ-NP-Za-km-z]{21,22}$"},
  "credentialId":{"type":"string","pattern":"^urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"},
  "repository":{"type":"string","pattern":"^https://github\\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$"},
  "sha1":{"type":"string","pattern":"^sha1:[0-9a-f]{40}$"},
  "sha256":{"type":"string","pattern":"^sha256:[0-9a-f]{64}$"},
  "digest":{"anyOf":[{"$ref":"#/$defs/sha1"},{"$ref":"#/$defs/sha256"}]},
  "artifact":{
   "type":"object","required":["id","type","digest"],"additionalProperties":False,
   "properties":{
    "id":{"type":"string","minLength":1},
    "type":{"enum":["SourceRevision","Package","Image"]},
    "digest":{"$ref":"#/$defs/digest"},
    "registry":{"description":"Where the artifact is kept: the repository, or the package or image registry.","type":"string","pattern":"^https://[A-Za-z0-9.-]+(/[A-Za-z0-9_.-]+)*$"},
    "location":{"description":"The place of the artifact in its registry.","type":"string","minLength":1},
    "reason":{"description":"Why the maintainer rejected the commit.","type":"string","minLength":1},
    "test":{"type":"object","required":["name","result","digest"],"additionalProperties":False,"properties":{
      "name":{"type":"string","minLength":1},"result":{"enum":["Passed","Failed"]},"digest":{"$ref":"#/$defs/sha256"}}},
    "decision":{"enum":["Approved","Rejected"]},
    "environment":{"enum":["Staging","Production"]},
    "resource":{"description":"The Kubernetes resource that runs the image.","type":"string","pattern":"^Deployment/[a-z0-9.-]+$"},
    "deployedAt":{"type":"string","format":"date-time"},
    "containerImage":{"description":"The image reference the resource runs.","type":"string","minLength":1}},
   "allOf":[{"$ref":"#/$defs/artifactRules"}]},
  "artifactRules":{
   "description":"A source revision is a git commit, a package is named by its Maven purl and an image by its reference. A commit is identified by its sha1 digest, a package and an image by their sha256 digest.",
   "allOf":[
    {"if":{"required":["type"],"properties":{"type":{"const":"SourceRevision"}}},"then":{"properties":{"id":{"pattern":"^urn:git:sha1:"},"digest":{"$ref":"#/$defs/sha1"}}}},
    {"if":{"required":["type"],"properties":{"type":{"const":"Package"}}},"then":{"properties":{"id":{"pattern":"^pkg:maven/"},"digest":{"$ref":"#/$defs/sha256"}}}},
    {"if":{"required":["type"],"properties":{"type":{"const":"Image"}}},"then":{"properties":{"id":{"pattern":"^[a-z0-9.-]+(:[0-9]+)?/[a-z0-9._/-]+(:[A-Za-z0-9_.-]+)?$"},"digest":{"$ref":"#/$defs/sha256"}}}}]}}}
open(pathlib.Path(__file__).resolve().parent.parent / "provenance" / "v1.schema.json", "w").write(json.dumps(schema,indent=2,ensure_ascii=False)+"\n")
