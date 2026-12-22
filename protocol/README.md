# Scientific protocols and evidence provenance

The evidence unit is a publication. The analytical corpus contains 120 publications identified through the complementary (84) and database (36) routes. The retrieval window is 1 January 2021–30 April 2026. The corpus is a purposively selected, non-probability integrative-review sample; it is not a census or probability sample of the literature. The workbook contains the search strategy, eligibility criteria, screening decisions, frozen coding rules, source-level records and appraisal.

## Selection and classification

The 20,930 occurrences reduce to 16,962 within the cutoff and 14,597 canonical records. Of these, 757 advanced to author-verified screening. Only that advanced queue was initially human-screened. There were 529 reports sought, five not retrieved, 524 assessed, 478 excluded and 46 eligible. Ten eligible reports were cross-route rediscoveries; 36 added to the 84-publication complementary set. Broad eligibility and contribution to the purposive analytical corpus are different decisions. A broadly relevant report excluded under FT-E7 is not necessarily scientifically irrelevant. Historical complementary-route labels are retained in the primary register, but the complete initial citation-chain provenance is unavailable.

The retrospective sample uses seed 20261209, drawing 300 of 12,281 structured exclusions and 200 of 1,559 uncertain records, without replacement from numerically sorted IDs. `screening_audit.csv` preserves the sample and provisional assessment categories (16 potential inclusions, 56 candidate exclusions, 428 unresolved). `screening_followup.csv` records the source identities and preliminary contribution assessment of the 16. No validated screening miss-rate or final nonredundancy determination is claimed.

## Coding and reliability

The frozen rules in the workbook govern the primary classifications. Levels 2 and 3 in secondary publications refer to traceable underlying evidence, not a new experiment performed by the secondary publication. A score of zero means no qualifying reported evidence, not proven absence. Mechanisms are nonexclusive. The primary ordinal assignments and conditional alternatives are separately identified in the study map.

`paired_mechanism_codes.csv` reconstructs 128 historical pairs from 54 recorded disagreements and 74 inferred equal pairs. `candidate_mechanism_codes.csv` preserves the numeric classifications in the separate 32-publication diagnostic sample; original source locators are available in the pinned historical repository files listed in `provenance.json`. `diagnostic_candidate_assessments.csv` contains the two subsequent candidate assessments, retaining NR as unresolved. None is represented as a new independently completed human coding exercise. The paired-code computation uses 5,000 whole-study bootstrap resamples (seed 20261207). Restricted substitutions hold non-sampled records fixed; the distributions describe evidence coverage and classification sensitivity, not validated maturity rankings.

`sensitivity_changes.csv` supplies the 58 field-level alternatives and source rationales across 25 publications. `secondary_category_trace.csv` identifies the 289 positive boundary/mechanism assignments from secondary publications, for traceability rather than counting them as independent primary studies. `additional_sensitivity_summary.csv` preserves the reported earlier diagnostic results as distinct scenarios. Recovered H/G records are supplied in hg_recorded_assessments.csv, hg_scenario_map.csv and hg_assessor_alternatives.csv. Recorded and conditional decisions remain distinct from the primary and cumulative scenarios. The cumulative scenario is not combined with those earlier diagnostics.

## Reference traceability

The original and current citation keys are linked in `references/citation_crosswalk.csv`. Source availability, initial citation-scope decisions and revised dispositions are distinct. Publication identities and fingerprints permit source tracing, not a claim of complete independent re-certification. The DOI, locator and source rationale are retained where recorded. Publisher full texts are not redistributed.

## Interpretation in Revision 2

H/G distributions are historical and conditional diagnostics only; they do not establish corpus-wide reporting gaps. Targeted substitution changes H0 from 54 to 45 and G0 from 52 to 41; cumulative substitution yields H0=56 and G0=48. Later weighted agreement is 0.567 (H) and 0.652 (G); binary agreement is 0.549 and 0.339. No additional independent human recoding is claimed. The weighted screening extrapolation is 12281*11/300 + 1559*5/200 = 489.2783 potential candidates, not confirmed eligible records.
