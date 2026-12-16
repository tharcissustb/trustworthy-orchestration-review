# Trustworthy Orchestration of Intelligent Systems

**A Synthesis of Interfaces, Failures, Mechanisms, and Assurance**

Evidence and reproducibility companion · Version 2.0.0 · 17 December 2026

Tharcisse Ndayipfukamiye, Jianguo Ding, and Huansheng Ning

## Overview

This companion supports an integrative review of 120 publications on trustworthy orchestration across cyber–physical systems, human–AI teaming, distributed intelligence, digital twins, and governance. The review connects a five-axis evidence descriptor, four interface-failure boundaries, eight orchestration mechanisms and a claim-specific perturbation-aware evaluation framework. The scientific records and executable examples enable inspection of the reported analyses and their limitations.

## Contents

| Directory | Purpose |
|---|---|
| `outputs/` | One authoritative evidence workbook and release manifest |
| `data/` | Retrieval-frame exports, analytical study map, count and co-occurrence tables used by verification scripts |
| `protocol/` | Selection, classification, reliability and sensitivity records, methodological provenance |
| `references/` | Bibliography, study/citation crosswalk and source traceability |
| `code/` | Integrity, evidence, reliability and screening verification scripts |
| `validation/` | Canonical mobility model, historical diagnostic replays, expanded factorial reconstruction and synthetic H/G examples |

The workbook preserves the primary study-level records and makes the current dashboard and conditional sensitivity scenario directly accessible. The two large retrieval sheets are supplied as CSV exports in `data/`, avoiding a second competing workbook and preserving all 20,930 occurrences and 14,597 canonical records. The historical source workbook remains identifiable by its SHA-256 fingerprint in `protocol/provenance.json`.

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

The primary synthesis remains a purposively curated non-probability corpus, not an estimate of literature-wide prevalence. The 58 alternative classifications are conditional sensitivity tests, not independent author recoding. The archived mechanism agreement reconstructs 74 equal pairs from the final map; earlier H/G diagnostic summaries are supplied as reported, not independently recomputed from unavailable individual assessment sheets. The retrospective screening audit is not a validated miss-rate estimate. The computational illustration is a one-dimensional kinematic point-mass model, not field-safety evidence. The expanded design contains 4,800 behavior-setting runs and 1,600 deadline-only diagnostic runs; the executable reconstruction is based on the archived model and documented settings. The 24 constructed H/G assertions demonstrate metric executability, not observed human or institutional performance.

## Citation and availability

Use `CITATION.cff` when citing this companion. The development repository is https://github.com/tharcissustb/trustworthy-orchestration-review. Historical archived versions are identified by the Zenodo concept DOI https://doi.org/10.5281/zenodo.23201429. The version-specific archive supplied with the current manuscript is identified by `outputs/release_manifest.json` and `SHA256SUMS.txt`; the historical public DOI does not imply that this version has already been deposited.

## Licensing

See `LICENSE`. Publisher full texts are not included. Third-party bibliographic records, titles and abstracts remain subject to source terms.
