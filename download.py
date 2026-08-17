from datasets import load_dataset
from huggingface_hub import snapshot_download

ds = load_dataset("xlangai/spider", split="validation")
print("questions:", len(ds))
print("first one:", ds[0])

path = snapshot_download(
    repo_id="prem-research/spider",
    repo_type="dataset",
    local_dir="data/spider",
)
print("downloaded to:", path)