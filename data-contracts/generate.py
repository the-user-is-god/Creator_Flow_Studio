"""Regenerate /schemas/*.schema.json and /data-contracts/examples/*.json from the Pydantic contracts."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT))
from creatorflow_contracts import SCHEMAS, SCHEMA_VERSION  # noqa: E402
import examples  # noqa: E402

(OUT := ROOT.parent / "schemas").mkdir(exist_ok=True)
(EX := ROOT / "examples").mkdir(exist_ok=True)
assert set(SCHEMAS) == set(examples.ALL), "every contract needs an example"
for name, model in SCHEMAS.items():
    schema = model.model_json_schema(mode="serialization")
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "$id": f"https://schemas.creatorflow.local/{SCHEMA_VERSION}/{name}.schema.json", **schema}
    (OUT / f"{name}.schema.json").write_text(json.dumps(schema, indent=2) + "\n")
    inst = examples.ALL[name]()
    (EX / f"{name}.example.json").write_text(inst.model_dump_json(indent=2, exclude_none=True) + "\n")
print(f"wrote {len(SCHEMAS)} schemas and examples")
