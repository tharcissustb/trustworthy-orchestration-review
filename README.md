# Trustworthy Orchestration of Intelligent Systems

**A Synthesis of Interfaces, Failures, Mechanisms, and Assurance**

Evidence and reproducibility companion · Version 2.1.0 · 22 December 2026

Tharcisse Ndayipfukamiye, Huansheng Ning, and Jianguo Ding

## Overview

This companion supports an integrative review of 120 publications on trustworthy orchestration across cyber–physical systems, human–AI teaming, distributed intelligence, digital twins, and governance. The review connects a five-axis evidence descriptor, four interface-failure boundaries, eight orchestration mechanisms and a claim-specific perturbation-aware evaluation framework. The scientific records and executable examples enable inspection of the reported analyses and their limitations.

## Start here

- [Supplement A — Evidence Workbook](supplements/Supplement_A_Evidence_Workbook.xlsx)
- [Supplement B — Extended Methods and Results](supplements/Supplement_B_Extended_Methods_and_Results.pdf)
- [Release manifest](outputs/release_manifest.json) and [SHA-256 inventory](SHA256SUMS.txt)
- [Fresh factorial verification record](outputs/fresh_factorial_verification.json)

Release 2.1.0 supersedes the December 17 companion ([v2.0.0](https://github.com/tharcissustb/trustworthy-orchestration-review/tree/v2.0.0)). The finalized Supplement A retains its internal workbook revision 2.0.0; its bytes are unchanged. Historical records remain accessible through pinned commits and tags.

## Contents

| Directory | Purpose |
|---|---|
| `supplements/` | Supplement A — evidence workbook; Supplement B — compiled PDF and LaTeX source |
| `outputs/` | Release manifest and saved factorial verification |
| `data/` | Retrieval-frame exports, analytical study map, count and co-occurrence tables used by verification scripts |
| `protocol/` | Selection, classification, reliability and sensitivity records, methodological provenance |
| `references/` | Bibliography, study/citation crosswalk and source traceability |
| `code/` | Integrity, evidence, reliability and screening verification scripts |
| `validation/` | Canonical mobility model, historical diagnostic replays, expanded factorial reconstruction and synthetic H/G examples |

The workbook preserves historical study-level records and explicitly qualifies H/G distributions and alternative scenarios as diagnostics. The two large retrieval sheets are supplied as CSV exports in `data/`, avoiding a second competing workbook and preserving all 20,930 occurrences and 14,597 canonical records. The historical source workbook remains identifiable by its SHA-256 fingerprint in `protocol/provenance.json`.

## Reproduce the reported checks

Use Python 3.13 (the package was checked with Python 3.13.5), or a compatible environment with the dependencies in `requirements.txt`. From the extracted archive root:

```bash
python -m pip install -r requirements.txt
python code/verify_release.py
python code/verify_evidence.py
python code/verify_reliability.py
python code/verify_screening.py
python validation/mobility/verify.py
python validation/verify_hg_examples.py
python validation/reconstruct_factorial.py
```

The first command after installation checks the frozen file inventory. The next three check the primary and conditional counts, coding reconstruction, historical substitutions, and screening sample. The validation commands verify the canonical model outputs and regenerate the constructed synthetic examples and expanded factorial results. Regeneration can overwrite computational outputs; use a working copy if preservation of the exact frozen archive bytes is required. To regenerate the original canonical mobility outputs from scratch, first run `python validation/mobility/simulate.py` and `python validation/mobility/replay_reconstructed.py` in a working copy. Compressed traces may have different gzip timestamps while preserving decompressed contents.

## Scientific scope

The primary synthesis remains a purposively curated non-probability corpus, not an estimate of literature-wide prevalence. The 58 alternative classifications are conditional sensitivity tests, not independent author recoding. The archived mechanism agreement reconstructs 74 equal pairs from the final map; recovered H/G judgments and six distinct classification scenarios are supplied separately; assessor independence is not established. Corpus-wide H/G quantitative interpretations and comparative mechanism maturity rankings are withdrawn; historical scores and all alternative scenarios are retained only as methodological diagnostics. The retrospective screening audit is not a validated miss-rate estimate. Stratum-weighted extrapolation yields approximately 489 potential candidates (3.54%), not confirmed missed inclusions. The computational illustration is a one-dimensional kinematic point-mass model, not field-safety evidence. The expanded design contains 4,800 behavior-setting runs and 1,600 deadline-only diagnostic runs; the executable reconstruction is based on the archived model and documented settings. The 24 constructed H/G assertions demonstrate metric executability, not observed human or institutional performance.

## Citation and availability

Use `CITATION.cff` when citing this companion. The development repository is https://github.com/tharcissustb/trustworthy-orchestration-review. Historical archived versions are identified by the Zenodo concept DOI https://doi.org/10.5281/zenodo.23201429. This release package is identified by `outputs/release_manifest.json` and `SHA256SUMS.txt`; the historical public DOI does not imply that this version has already been deposited.

The saved fresh factorial verification record is included in `outputs/fresh_factorial_verification.json`. The final packaging checks reproduce the evidence, reliability, screening, stored mobility checks and synthetic assertions; the factorial record is carried forward from the earlier rerun. The article source and PDF are maintained separately to avoid distributing an obsolete article version.

## Licensing

See `LICENSE`. Publisher full texts are not included. Third-party bibliographic records, titles and abstracts remain subject to source terms.
