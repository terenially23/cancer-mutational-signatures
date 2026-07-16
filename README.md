# Cancer Mutational Signature Explorer

Extracts mutational signatures from real TCGA melanoma (SKCM) somatic mutation data and
explains, in plain English, what likely caused each signature (UV damage, smoking,
BRCA-deficiency, aging, APOBEC activity, etc.).

Designed to be **expandable**: swap the cancer type/cohort and the same pipeline runs —
nothing here is melanoma-specific except the input data and the interpretation of the
final signature list.

## Why Colab, not local

The heavy parts of this project (a ~3GB reference genome install, PyTorch, and the raw
mutation data) are big enough that we deliberately keep them OUT of your laptop's disk
and out of git. Instead:

- **This repo** holds only code, small config, and small result outputs (plots, a
  signatures CSV) — lightweight, committed as we go.
- **Google Colab** (a free cloud notebook environment) does the actual heavy lifting:
  downloading the reference genome, pulling the mutation data from GDC, running
  `SigProfilerExtractor`. All of that lives on Google's disk, not yours, and disappears
  when the session ends.

## How it works

1. **Data**: 472 public, open-access MAF (Mutation Annotation Format) files for
   TCGA-SKCM (melanoma), pulled directly from the NCI Genomic Data Commons (GDC) API —
   no login/registration required, ~103MB total. See `scripts/download_maf.py`.
2. **Matrix generation**: `SigProfilerMatrixGenerator` converts the combined mutation
   list into a matrix of mutation-type counts per sample (96-channel trinucleotide
   context, the standard representation for signature analysis).
3. **Signature extraction**: `SigProfilerExtractor` runs non-negative matrix
   factorization (NMF) on that matrix to find the smallest set of recurring "signatures"
   that explain the mutation patterns, and matches each one against the official COSMIC
   reference signature catalogue.
4. **Explanation layer**: `signatures/reference.py` maps each matched COSMIC signature ID
   to its known real-world cause, and generates a plain-English report — e.g. "Sample
   TCGA-XX-XXXX shows strong SBS7a/b/c/d activity, consistent with UV-light-induced DNA
   damage, as expected for a skin cancer."

## Project layout

- `scripts/download_maf.py` — queries the GDC API for TCGA-SKCM MAF files and combines
  them into one file suitable for SigProfilerMatrixGenerator input.
- `signatures/reference.py` — COSMIC signature ID -> known cause/etiology lookup, plus
  the narration function.
- `notebooks/mutational_signature_analysis.ipynb` — the actual Colab notebook: installs
  dependencies + reference genome, runs the download script, runs matrix generation +
  extraction, saves small result outputs back into `results/`.
- `results/` — small outputs only (signature plots as PNG, `signatures_summary.csv`,
  the narrated report as text). Never contains raw data or the reference genome.

## Status

Scaffolded. Next step: open the notebook in Colab and run it end to end against the real
TCGA-SKCM data.

## Expanding to other cancer types

Everything in `scripts/download_maf.py` takes a GDC `project_id` (e.g. `TCGA-LUAD` for
lung, `TCGA-BRCA` for breast) as a parameter. Re-running the notebook with a different
project ID and a new `results/<project_id>/` output folder is the entire "port to a new
cancer type" step — no changes needed to the matrix generation, extraction, or
explanation logic.
