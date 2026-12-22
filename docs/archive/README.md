# Historical records

Start with the [current evidence guide](../README.md) for the completed study.
Older decisions below explain how the current procedures were reached. The
links use fixed revisions where an earlier document was replaced.

| Record | Why it is retained |
|---|---|
| [Pilot-50](https://github.com/Rahul-DS25M008/painting_restoration_eval/tree/pilot-50-complete) | Earlier design, separate population. |
| [Original proposal](../proposal/Rahul_Thesis_Proposal.docx) · [Final proposal](../proposal/Rahul_Thesis_Proposal_Final.docx) | Planned work. Use the [roadmap](../final_notebook_roadmap.md) for executed scope. |
| [Intermediate notebook excerpts](../presentations/data_engineering/Rahul_Data_Engineering_Notebook.pdf) · [Presentation](../presentations/data_engineering/Rahul_Data_Engineering_Presentation.pdf) | Data engineering milestone before the later supplements. |
| [Scratch prompt contract](../notebook_11_scratch_prompt_ablation_contract.md) · [SDXL contract](../notebook_12_partial_evaluation_contract.md) | Historical input paths referenced by the executed notebook records. |
| [Design history](../dashboard_design_finalists/README.md) · [Asset checkpoint](../finished_tabs_asset_checkpoint.md) | The validation tools and published records use original paths and checksums. |
| [Scheduler history](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/2c97d2b0035677a3fcec9cfd9a1a80a411e3ba0c/tools/streamlit_scheduler/README.md) | Initial test schedule, canary removal, deployment migration and first fallback investigation. Use the [current scheduler guide](../../tools/streamlit_scheduler/README.md) for operation. |
| [October review package](../../outputs/36_supervisor_publication_reproducibility_package/package/README.md) · [Supervisor snapshots](../supervisor/README.md) | Read with the [errata](../errata/2026-10-03/README.md) and later D03/D04 reports. |
| [Earlier provenance ledger](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/a1e78ea39d46b7e7d5c13eea6944b17ab00d573c/docs/provenance_exceptions.md) | The [reproducibility guide](../reproducibility.md#provenance-exceptions) now covers the outstanding limitations. |

The two active GitHub Actions workflows publish the Academy and check the
museum. Keeping both in `.github/workflows/` preserves deployment and monitoring.
