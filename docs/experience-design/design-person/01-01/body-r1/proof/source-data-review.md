# BODY-R1 independent source / dimensions review

Reviewed BODY-R1 at the recovered `7fe3635` working tree (2026-12-11 JST). Read-only review; no model generator was run and no repository file was edited.

## Result

No blocking mismatch found in the fixed originals, saved models, measurements, box ledger, or documented transformation formulas. No stored model or measurement correction is needed on this evidence.

## Evidence

- Four frozen originals in `data/source-register.json`: SHA-256, Git blob SHA-1, byte counts all match. M uses v16, F uses v17, both actual open and relaxed_down files.
- All 168 geometry-audit model hashes and all 178 UV-audit model hashes match saved files. The UV total includes 10 diagnostic texture variants and does not imply 178 body cases.
- 56 measurement records independently recomputed from saved model boxes and `scipy` Euler transforms. Saved seat models supplied sitting dimensions; infant sitting fields remain null.
- All 4,704 rows in `data/box-dimensions.csv` match model UUIDs, from/to/origin/rotation and local edge lengths. Measurement plus ledger and standard-source equality checks total 25,752 numeric comparisons; max error 4.849454171562684e-13 u, below 1e-7 u tolerance.
- M-standard and F-standard measurement/T geometry exactly matches corresponding frozen source geometry within tolerance.
- `data/age-anchors.json` matches the literal AGE_ROWS in `tools/body_rules.py`.
- Independently evaluated age interpolation, height excursions, arm factor, torso/leg allocation and original thigh:shin ratios for all 56 cases: 672 comparisons, max error 4.973799150320701e-13 u.
- `design.md` coefficients, age tables, 7 independent axes, dimensional limits and connection policy agree with the saved transformation code. `measurement-contract.md` baseline dimensions, coordinate conventions and seat fixture definitions agree with saved models and measurements.
- Technical PASS is expressly limited to enumerated cases and finite probes; it is distinct from visual review and user adoption. No continuous-domain or MOD/animation approval is asserted.

## Documentation improvement identified during review (now reflected in design.md section 8)

Recovered `tools/create_case.py` and `proof/authoring-tool-audit.json` provide a tested single-case authoring path, but `design.md` section 8 currently only shows full reproduction and raw derive/admissibility. Add a concise single-case CLI example and links to the authoring/boundary audits. This avoids requiring a full 56-case rebuild to reproduce a new valid body input. The helper rejects existing outputs and invalid inputs; originals stay immutable.

## Limits of this review

This review does not replace complete comparison-figure/PDF visual inspection. External statistical tables were checked for their recorded separation from model design values, not independently re-fetched. No model was regenerated, adopted, or approved for gameplay.
