# Documentation and evidence guide

The numbered Controlled-300 pipeline, D01 method selection, D02 focused portrait audit, and D03/D04 physical-damage study are complete. The museum has eight principal rooms and two supplementary rooms. The expert survey remains optional and unexecuted.

## Current entry points

| Need | Start here |
|---|---|
| Study scope, findings and live links | [Repository README](../README.md) |
| Results and scientific checks | [Examples and sensitivity checks](framework_evidence_chain.md) · [Corrected tables](errata/2026-10-03/README.md) |
| Methods and evaluated model settings | [Methodology](methodology_notes.md) · [Model audit](model_audit_notes.md) |
| Notebook completion and source evidence | [Roadmap](final_notebook_roadmap.md) · [Evidence audit](evidence_dependency_audit.md) |
| Literature and limits on citation use | [Literature catalog](literature_reference_log.md) |
| Reproduction and known provenance gaps | [Reproducibility](reproducibility.md) · [Provenance exceptions](reproducibility.md#provenance-exceptions) |
| Learning and defence preparation | [39-chapter Academy](academy/README.md) · [Recorded revision Q&A](notebook_revision_and_defence_qa.md) |
| Museum design and supplementary-room delivery | [Design index](dashboard_design_finalists/README.md) · [Physical-study validation](dashboard_design_finalists/physical_damage_study_validation.md) |
| Supervisor snapshots and archive scope | [Supervisor guide](supervisor/README.md) · [Zenodo publication](zenodo_publication.md) · [Reporting errata](errata/2026-10-03/README.md) |
| Deployment and history | [Availability checks](../tools/streamlit_scheduler/README.md) · [Archive index](archive/README.md) |

## Which measurements belong together?

| Question | Appropriate evidence |
|---|---|
| Which pipeline led a benchmark measure? | N21 case-weighted means across 2,320 damaged cases. Structural affinity additionally includes 300 controls. |
| Do the pipelines differ across paintings? | Corrected N26 results using the same four canonical damage types on each of 300 paintings. |
| What do PSNR and SSIM miss? | N13 and N14 scores on identical cases, plus N26 correlations. N28 separately compares MAE and SSIM with the broader framework. |
| How do SD prompts compare? | The same 300 scratches in both N18 prompt arms. |
| How should physical restorations be judged? | D04 preservation, boundary, variation and visual evidence. Physical images have no clean reference. |

## Supplementary reports

- **D02 focused portrait audit:** [illustrated audit](../outputs/d02_portrait_skin_tone_and_hand_restoration_audit/reports/portrait_skin_tone_and_hand_audit.html). It reuses Controlled-300 outputs; 45 matched hand/control cases come from 20 paintings. Its automated visual assessment has researcher review and masked model identities, not independent expert ratings.
- **D03 physical-damage preparation:** [source, preprocessing and mask report](../outputs/d03_real_damage_dataset_preparation/reports/real_damage_dataset.html). Ten separate physically damaged painting photographs, two per category, have reviewed selected repair targets.
- **D04 physical restoration and evaluation:** [illustrated four-method report](../outputs/d04_real_damage_restoration_and_evaluation/reports/real_damage_evaluation.html). Forty primary restorations plus 30 additional SD candidates support descriptive inspection and ten four-seed groups, without clean-reference accuracy claims.

## Current guidance versus historical records

The dated planning sections in the roadmap, evidence audit and design contracts explain decisions at their original dates. Their current summaries identify which stages have since completed. Historical pilot numbers are not current benchmark counts.

Executed notebooks, saved reports, producer manifests, archived PDFs, release packages and checksum-pinned visual validation records retain their original bytes. Older wording in those records is not a current task list. Read it with the current guides, errata and provenance ledger rather than rewriting evidence. The October N36/Zenodo v1.0.0 delivery predates D03/D04; the physical supplement is maintained separately in this repository.

Documentation updates do not rerun experiments, remove recorded qualifications or establish independent reproduction.
