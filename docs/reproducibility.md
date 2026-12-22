# Reproducibility and evidence records

The numbered experiments and supplements D01–D04 are complete. Current entry
points are the [notebook roadmap](final_notebook_roadmap.md),
[methods](methodology_notes.md), [evidence audit](evidence_dependency_audit.md)
and [provenance exceptions](#provenance-exceptions).

## Reproducing a run

Use the source revision, configuration, input identities, model checkpoint and
environment recorded in that run's manifest. A dashboard installation does not
include every inference dependency. Notebooks contain the experimental sequence;
`src/restoration_eval/` contains its reusable implementation. Saved outputs are
evidence of the recorded execution, not a promise that a different environment
will produce identical results.

Each producer owns its output directory. Input checks, identity joins, eligibility
rules and output validation precede its completion gate. Manifests and artifact
indexes connect files to their sizes and hashes. Missing or mismatched evidence
must be reported explicitly; a related image or a newly calculated statistic is
not a substitute for the recorded result.

## Interpretation

Controlled-300 retains known references and explicitly defined image regions.
The physical-damage supplement has no clean reference and remains a separate
population. D04 uses targeted Stable Diffusion prompts; controlled comparators
use their recorded prompts. These comparisons are descriptive. Repeated seeds
measure disagreement, not calibrated correctness. Visual review is distinct
from independent expert assessment.

## Publication and maintenance

Use the recorded publication manifests for GitHub/Hugging Face artifact retrieval.
The Zenodo v1.0.0 release is an immutable Controlled-300 snapshot and excludes
D03/D04. Later documentation and presentation changes do not rerun experiments
or replace their historical validation results. The section below
records known provenance limitations.

Refresh the local inventory with `python tools/build_project_inventory.py --root . --hash-mode partial`
after maintained files change. This refreshes the local CSV and its compact receipt. Keep the original
producer manifests and published release intact.

## Provenance exceptions

| Record | Evidence and remaining limit |
|---|---|
| [N29 manifest](n35_n29_manifest_discrepancy.md) | The explanation and neighbour tables, 24 figures, report and validation table matched their recorded checksums. The later manifest digest could not be reconstructed. This limits packaging traceability. |
| [N35 deployment](../outputs/35_dashboard_and_deployment_validation/reports/deployment_readiness.md) | The saved notebook differs from its recorded source hash. The exact executed source remains unresolved. [Four dependency warnings and ten unmeasured checks](../outputs/35_dashboard_and_deployment_validation/validation/dashboard_checks.csv) remain open, including environment, browser, performance and deployment qualifications. |
| [N36 package](../outputs/36_supervisor_publication_reproducibility_package/reports/reproducibility_appendix.md) | The closeout recorded 859 passes, zero blockers and 16 warnings. The 16 include the 14 from N35 and both hash discrepancies above. An independent end-to-end rerun remains unverified. |
| D03 and D04 | Both runs record the same unavailable workflow guide. The November investigation verified 31 D03 scientific files, the D03 index and all 14 D03 and 428 D04 artifact records. The remaining gap concerns the exact instructions available at execution. |

The historical guide had SHA-256
`112c94ce90599e119a812af491216f3b2ae6df4f56d81e0a22241472d4601e22`.
The November 17 investigation found no match among 83 committed revisions checked
with both LF and CRLF endings. The completion tests use a temporary documentation
fixture. They cannot recover that input. See the [original investigation](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/a1e78ea39d46b7e7d5c13eea6944b17ab00d573c/docs/provenance_exceptions.md)
for the scope of those checks.

Use the [reporting corrections](errata/2026-10-03/README.md) with the historical
N26, N33 and N36 tables. Updated export code does not establish that the revised
notebook source was used for the original run.
