from datasets import load_dataset
from huggingface_hub import snapshot_download

ds = load_dataset("xlangai/spider", split="validation")

db_ids = set(ds["db_id"])
patterns = [f"database/{db_id}/*" for db_id in db_ids]

print("questions:", len(ds))
print("databases needed:", len(db_ids))

path = snapshot_download(
    repo_id="prem-research/spider",
    repo_type="dataset",
    local_dir="data/spider",
    allow_patterns=patterns,
)
print("downloaded to:", path)