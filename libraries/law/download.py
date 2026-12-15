"""Download the Canadian case law benchmark into data/law/."""

from pathlib import Path

from huggingface_hub import hf_hub_download

DATASET_NAME = "UBC-VL/CanLegalRAGBench"
FILE_NAMES = ["documents.parquet", "queries.parquet"]

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
DOWNLOAD_FOLDER = PROJECT_FOLDER / "data" / "law"

for file_name in FILE_NAMES:
    saved_path = hf_hub_download(
        repo_id=DATASET_NAME,
        filename=file_name,
        repo_type="dataset",
        local_dir=DOWNLOAD_FOLDER,
    )
    print(f"Saved {saved_path}")
