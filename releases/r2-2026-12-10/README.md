# Trustworthy orchestration — R2 reproducibility companion

**Version: r2-2026-12-10.** This companion identifies the R2 evidence supporting the revised article. The Zenodo concept DOI is `10.5281/zenodo.23201429`; historical October version DOI is `10.5281/zenodo.23201430`; R2 version DOI is `10.5281/zenodo.25037222` (reserved in the Zenodo draft when this package was prepared). Check the DOI resolver for actual publication status. The approved manuscript with synchronized availability identifiers and its supplementary document are identified by their hashes in `release_manifest.json`. The original 120-publication workbook is preserved as the historical analytical input and must match its recorded SHA-256. It is intended to accompany this ZIP as a separate file in the same Zenodo version.

## Selection reconciliation

20,930 raw occurrences − 3,968 date exclusions = 16,962; − 2,365 duplicates = 14,597 unique. Of these, 12,281 rule-excluded, 1,559 uncertain, 757 advanced. Of the advanced records, 228 excluded at title/abstract; 529 reports sought, five unavailable, 524 assessed. Of 524 assessed, **478 excluded, 46 eligible**; 10 cross-route rediscoveries, 36 unique database inclusions. The latter and 84 complementary inclusions form the 120-publication non-probability convenience sample. This corrects the earlier README count of 488 by separating full-text exclusions from eligible cross-route rediscoveries. The 120-study baseline is unchanged.

## Contents and provenance

- `reliability/`: original conditional reconstruction, 54 recorded disagreements/74 inferred equal cells; aggregate and mechanism-specific results; 32-study AI-assisted candidate codes and substitution results. No claim of new independent human agreement. Candidate rules differ from archived rules and do not overwrite them. Original source-located rationales and verification workbooks are retained in the internal author package pending provenance/rights review.
- `screening/`: sampling script, frozen criteria, minimal sample identifiers and provisional decisions. 300 excluded + 200 uncertain; 16 eligible candidates, 56 candidate exclusions, 428 unresolved. No author-validated eligibility decisions or population miss-rate estimate. Source URLs/locations are as recorded, not newly verified. Raw abstracts and author-identifiable review forms are excluded from this staged archive.
- `validation/REV03/`: self-contained canonical model, historical replays, metric-only bridge, full nominal traces, sensitivity results and executable verification. Historical workbook simulation values are not the final article values. Model-specific evidence only; no field safety claim.
- `citation_crosswalk.csv`: 120 unique included publications mapped to the cited bibliography (84 direct keys, 36 DOI aliases). Preserve workbook IDs.
- `references.bib`: complete corrected citation database with DOI and URL metadata retained.
- `references_manuscript.bib`: approved presentation bibliography used for the final article and supplement; displayed URLs removed. All citation keys retained. Check third-party metadata terms before publication.

## Reproduce and verify

Python 3.10+; `python -m pip install -r validation/REV03/requirements.txt` for the mobility model. Run `python verify_release.py` from this directory. To verify baseline-dependent reconstruction and sample selection, obtain the exact baseline workbook (see manifest; verify hash) and run `python verify_release.py --baseline /path/to/workbook.xlsx`. The latter regenerates the sampling and coding analyses in a temporary directory; no raw text is deposited by this script. To regenerate the mobility experiments use `cd validation/REV03`, `python simulate.py`, `python replay_reconstructed.py`, then `python verify.py`. The canonical outputs supersede the historical mobility section of the baseline workbook for article interpretation; historical outputs are preserved separately. Check archive checksums before rerunning scripts because regenerated output metadata may differ.

## Release conditions

Publish as a new versioned release, not a force-push over the historical snapshot. Obtain author confirmation of coding provenance, AI acknowledgment, rights and permissions; confirm the reserved version DOI resolves to this exact deposited companion and the unchanged workbook before journal submission. Do not publish internal reviewer correspondence or raw source material in this public companion. Do not submit the raw evidence package in the main-manuscript upload slot.
