"""Download and combine public TCGA somatic mutation (MAF) files from the GDC API.

Intended to run inside the Colab notebook (data/*.gz and the combined MAF land in
ignored folders, never in git). Works locally too if you ever want to test on a small
project, but for SKCM the combined download is ~100MB -- fine either way, just kept in
Colab by convention so nothing large touches the repo or the laptop.

No authentication needed: these are "Masked Somatic Mutation" / MAF files, which are
GDC's open-access tier.
"""

import gzip
import io
import json
from pathlib import Path

import pandas as pd
import requests

GDC_FILES_ENDPOINT = "https://api.gdc.cancer.gov/files"
GDC_DATA_ENDPOINT = "https://api.gdc.cancer.gov/data"

# Columns SigProfilerMatrixGenerator needs from a MAF file.
KEEP_COLUMNS = [
    "Hugo_Symbol",
    "Tumor_Sample_Barcode",
    "Chromosome",
    "Start_Position",
    "End_Position",
    "Reference_Allele",
    "Tumor_Seq_Allele1",
    "Tumor_Seq_Allele2",
    "Variant_Classification",
    "Variant_Type",
]


def list_maf_file_ids(project_id="TCGA-SKCM", page_size=500):
    """Query the GDC API for all open-access MAF file IDs for a given project."""
    query = {
        "filters": {
            "op": "and",
            "content": [
                {"op": "in", "content": {"field": "cases.project.project_id", "value": [project_id]}},
                {"op": "in", "content": {"field": "data_type", "value": ["Masked Somatic Mutation"]}},
                {"op": "in", "content": {"field": "data_format", "value": ["MAF"]}},
            ],
        },
        "fields": "file_id,file_name,file_size",
        "size": str(page_size),
    }
    resp = requests.post(GDC_FILES_ENDPOINT, json=query)
    resp.raise_for_status()
    hits = resp.json()["data"]["hits"]
    return [h["file_id"] for h in hits]


def download_and_parse_maf(file_id):
    """Download one gzipped MAF file and return it as a DataFrame (subset of columns)."""
    resp = requests.get(f"{GDC_DATA_ENDPOINT}/{file_id}")
    resp.raise_for_status()
    with gzip.open(io.BytesIO(resp.content), "rt") as f:
        df = pd.read_csv(f, sep="\t", comment="#", low_memory=False)
    available = [c for c in KEEP_COLUMNS if c in df.columns]
    return df[available]


def build_combined_maf(project_id="TCGA-SKCM", out_dir="data"):
    """Download all MAF files for a project and write one combined MAF TSV."""
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    file_ids = list_maf_file_ids(project_id)
    print(f"Found {len(file_ids)} MAF files for {project_id}.")

    frames = []
    for i, file_id in enumerate(file_ids, 1):
        try:
            frames.append(download_and_parse_maf(file_id))
        except Exception as e:
            print(f"  [{i}/{len(file_ids)}] skipped {file_id}: {e}")
            continue
        if i % 50 == 0 or i == len(file_ids):
            print(f"  [{i}/{len(file_ids)}] downloaded")

    combined = pd.concat(frames, ignore_index=True)
    combined_path = out_path / f"{project_id}.combined.maf"
    combined.to_csv(combined_path, sep="\t", index=False)
    print(f"Wrote combined MAF ({len(combined)} mutations, {combined['Tumor_Sample_Barcode'].nunique()} samples) to {combined_path}")
    return combined_path


if __name__ == "__main__":
    import sys

    project = sys.argv[1] if len(sys.argv) > 1 else "TCGA-SKCM"
    build_combined_maf(project)
