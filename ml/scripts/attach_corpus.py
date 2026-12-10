"""Attach CLIP embeddings + demo photos to the seeded store (idempotent)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
store = json.load(open(ROOT / "server/data/store.json"))
idx = json.load(open(ROOT / "assets/embeddings.json"))
n = 0
for r in store["complaints"]["rows"]:
    e = idx.get(r["display_id"])
    if not e:
        continue
    r["embedding"] = e["embedding"]
    r["phash"] = e["hash_hex"]
    r["image_url"] = "/uploads/" + Path(e["file"]).name
    r["local_file"] = e["file"]
    n += 1
json.dump(store, open(ROOT / "server/data/store.json", "w"))
print(f"attached embeddings to {n} complaints")
