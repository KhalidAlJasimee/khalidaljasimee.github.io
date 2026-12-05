# AGRDI data dictionary

Source of truth: research.json, publications.json, research-evidence.json and research-topics.json. Derived CSV and graph files are convenience exports. Do not combine incompatible estimates. Missing values are null in JSON or empty CSV cells; no imputation.

## Findings
Each id identifies one reported relationship or measure; publication_id joins to the publication catalogue. estimate_type is the metric (path, indirect coefficient, correlation, NCA d, consistency, weight, count or conceptual statement). estimate is as printed; p_value is a string to preserve inequalities. table and source_page are source locators, not page URLs. result and limitations preserve contextual notes, including confidence intervals where recorded. sample_size is the reported analysis/corpus size or null. No participant-level data.

## Measurement and model diagnostics
alpha, rho_a, composite_reliability and ave are construct-level printed values, not independent computations. r2, adjusted_r2, q2 are reported model diagnostics. Notes flag potential source anomalies; the atlas does not repair conflicting original results. Hypothesis matrix is a relationship extraction aid, not a complete verified H-number/decision matrix.

## Graph
Node ids are local persistent URIs unless a DOI or ORCID is known. Publication-scoped author nodes prevent unverified identity merging. Edges express authorship, source, affiliation, method, venue or topical relations, not observed citation links.

## Usage
Original articles must be cited. Publicly accessible does not imply a blanket open license. Templates and calculator code are provided for review and educational use; redistribution license pending explicit rights approval. CSV text starting with formula-like characters is prefixed with an apostrophe to reduce spreadsheet injection risk.

## Inference supplement
`data/inference.json` joins to findings by evidence_id. `reported_sd_or_se` preserves the table label's numerical dispersion (SD or SE; check table); t_statistic, ci_lower, ci_upper and ci_level are printed quantities, not computed. Decision labels are source-based or explicitly describe a significant path. These rows supplement, not multiply, finding records. `data/rights-review.json` records PDF copyright notices, not legal clearance.
