# Cancer Mutational Signature Explorer

<p align="center">
  <a href="https://cancer-mutational-signatures-tlly23.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-Open%20Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo">
  </a>
</p>

<!-- Update the badge URL above once deployed on Streamlit Community Cloud -- this is a placeholder. -->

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
5. **Interactive viewer**: `app.py` is a Streamlit app that reads the small precomputed
   `results/<project_id>/` outputs and lets you browse them — pick a cancer type, pick a
   sample, see its signature breakdown and plain-English explanation, plus a cohort-level
   average. It does **no** heavy computation itself, so it's cheap and fast to host
   publicly (see the Live Demo badge above).

## Project layout

- `scripts/download_maf.py` — queries the GDC API for TCGA MAF files (any `project_id`)
  and combines them into one file suitable for SigProfilerMatrixGenerator input.
- `signatures/reference.py` — COSMIC signature ID -> known cause/etiology lookup, plus
  the narration function.
- `notebooks/mutational_signature_analysis.ipynb` — the actual Colab notebook: installs
  dependencies + reference genome, runs the download script, runs matrix generation +
  extraction, saves small result outputs back into `results/`.
- `results/<project_id>/` — small outputs only (signature plots, `signature_proportions.csv`,
  the narrated report as text), one subfolder per cancer type. Never contains raw data or
  the reference genome.
- `app.py` — the Streamlit viewer. Auto-discovers every `results/<project_id>/` subfolder,
  so adding a new cancer type to the dropdown is just a matter of running the notebook
  again with a different `PROJECT_ID` and committing the new results folder.

## Status

Scaffolded, app built and smoke-tested locally with mock data. Next step: open the
notebook in Colab, run it end to end against real TCGA-SKCM data, commit the results, and
deploy the app to Streamlit Community Cloud.

## Expanding to other cancer types

Everything in `scripts/download_maf.py` takes a GDC `project_id` (e.g. `TCGA-LUAD` for
lung, `TCGA-BRCA` for breast) as a parameter. Re-running the notebook with a different
project ID and a new `results/<project_id>/` output folder is the entire "port to a new
cancer type" step — no changes needed to the matrix generation, extraction, explanation,
or app logic. The Streamlit app picks up new cancer types automatically the next time
it's redeployed (Streamlit Community Cloud redeploys on every push).

## Future work

- **Run additional cancer types** — lung adenocarcinoma (smoking signature) and breast
  cancer (APOBEC/BRCA signatures) are natural next additions; the pipeline already
  supports this via `PROJECT_ID`.
- **Custom upload** — let a visitor upload their own MAF file to the Streamlit app and see
  it matched against the precomputed COSMIC signatures (fitting against a known signature
  set is much cheaper than full de novo extraction, so this could plausibly run live
  without the heavy Colab step).
- **Cohort comparison view** — side-by-side signature comparison across cancer types once
  more than one has been run, rather than viewing one cohort at a time.
- **Clinical correlation** — join signature activity against public TCGA clinical metadata
  (age, survival, stage) to see whether signature burden correlates with outcomes.
- **Automated re-runs** — a scheduled job to periodically re-pull GDC data and refresh
  results as TCGA cohorts are updated, rather than a manual one-off Colab run.
- **Swap in SigProfilerAssignment** for known-signature fitting (faster, no NMF) as an
  alternative to de novo extraction, useful once you already have a reference signature
  set in mind.
