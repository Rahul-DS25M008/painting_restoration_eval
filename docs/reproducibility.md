# Reproducing and verifying the study

[Overview](../README.md) · [Study design](study.md) · [Verification](#verify-saved-evidence) · [Corrections](#reporting-corrections) · [Provenance](#provenance-exceptions) · [Historical documents](#historical-documents) · [Zenodo](#zenodo-release) · [Monitoring](#museum-monitoring) · [Image credits](#image-credits-and-reuse)

## Choose the right starting point

| Goal | Start here |
|---|---|
| Inspect a repair | Open the [museum](https://fhtw-painting-restoration-main.streamlit.app/) or download the relevant HTML report from the [study guide](study.md). |
| Check a thesis claim | Identify the population, candidate, region and metric. Follow the [reporting corrections](#reporting-corrections) to the saved source rows. |
| Repeat a computation | Use the recorded source revision, configuration, helper versions, model checkpoint, seeds, input identities and environment for that producer. Read the [exceptions](#provenance-exceptions) first. |
| Review the October delivery | Use the [N36 package guide](../outputs/36_supervisor_publication_reproducibility_package/package/README.md) and [Zenodo receipt](../config/publication/zenodo_published_record.json). D03 and D04 came later. |
| Recover a submission or an old file path | Use the [document checkpoint](#historical-documents). A full Git checkout includes its history. |

### Environments and inputs

The [local dashboard instructions](../README.md#run-the-dashboard-locally) install the Streamlit dependencies. The saved experiments used additional packages and, for learned inference, model weights and suitable hardware. The 36 numbered core run manifests record Python 3.12.6. The [experiment requirements](../requirements_experiments.txt) describe the installation recipe. Check the target manifest for exact versions, including Python, CUDA and hardware. [D01](../requirements_d01.txt), [N12A](../requirements_12a.txt), [publication tools](../requirements_publication.txt) and [tests](../requirements_test.txt) have separate requirements.

Start with a full clone including Git history and retained LFS assets. Keep new runs in a separate workspace. Select the [notebook stage](study.md#notebook-sequence) and inspect its run manifest and artifact index. Verify source hashes, ordered inputs and the expected upstream run IDs before executing cells. Reuse the recorded settings for preprocessing, mask geometry, model revision, prompt and seed. Record any differences and assign new outputs their own identity. The saved reports describe their original runs.

The [painting register](../data/raw/metadata/metadata_300.csv) identifies the controlled artworks. [Model selection](study.md#model-selection) explains the checkpoints and the limits of the training-data review. For D03, use [cohort v2.0.0](../data/raw/real_damage/metadata/approved_sources.json) and the [D03 policy](../config/datasets/real_damage_10.yaml). Join a physical case by dataset version, source hash and ID. The earlier cohort reused some IDs. Its previews and annotations cannot identify the replacements. The source annotation is tied to the 768-pixel input. D03 checks the mask again at 512 pixels for Stable Diffusion. D04 uses the [recorded prompts](../config/experiments/real_damage_sd_prompts.yaml).

### Retrieving bulk evidence

GitHub contains the code, compact indexes, reports and a subset of the outputs. For omitted data, look up the exact `local_relative_path` in the [external publication inventory](../outputs/inventory/external_artifact_publication.csv) and check the corresponding [storage configuration](../config/publication/external_storage.yaml). Use the pinned repository revision and recorded object or bundle. Check its size and checksum, then verify the member against its producer record before placing it at the declared path. The following PowerShell command computes a local digest for comparison.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'outputs/13_classical_metrics/metrics/classical_metrics.csv'
```

A missing input must remain explicit. An image from a nearby case or a recomputed metric cannot silently take its place. N32 publishes the [case and painting reports](https://huggingface.co/datasets/RahulMaddineni264/painting-restoration-eval-diagnostics/blob/c33bbd87e65fe96f9a81c1c794fd4a70f7226874/report_packages/v1/controlled_300/32_case_and_painting_report_generation/run_0d4ae193602944dda511bf54199105b1/reports/index.html) separately. N34 defines the candidates the museum can display. Numerical views read producer measurements using their recorded keys. The museum serves existing evidence without running inference.

## Verify saved evidence

Run from the repository root in the experiment environment with the required local tables available.

```powershell
$env:PYTHONPATH = Join-Path $PWD 'src'
python -B -m tools.verify_study_evidence
python -B -m unittest -v tests.test_reporting_errata tests.test_documentation tests.test_academy
```

The [evidence checker](../tools/verify_study_evidence.py) checks 44 N21 overall means and reconstructs eleven canonical Friedman statistics, their p-values and Kendall’s W. It verifies the median estimates and mean test statistics for 66 paired contrasts. The [supplementary comparisons](study.md#supplementary-checks-on-saved-measurements) use the saved measurements to examine PSNR and SSIM, HINT pilot overlap, seed choice and comparable scratch prompts. These checks do not rerun original randomisation tests, generate candidates or recompute adjusted p-values.

For a full regression run, install the test dependencies in the experiment environment, install Playwright Chromium and use Node 22 or later. Some tests need full Git history, local bulk evidence and a working browser. A deployment-only checkout is insufficient.

```powershell
python -m pip install -r requirements_test.txt
python -m playwright install chromium
$env:PYTHONPATH = Join-Path $PWD 'src'
python -B -m unittest discover -s tests -v
node --test (Get-ChildItem tests/*.cjs).FullName tools/streamlit_scheduler/worker.test.mjs
```

The [October validation record](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/errata/2026-10-03/validation.md) describes the checks performed then. Eight Pilot-50 integration tests and seven superseded SDXL v1 tests are historical skips. Keep skips separate from passes.

After maintained files change, refresh the project inventory with `python tools/build_project_inventory.py --root . --hash-mode partial`. Check the compact [inventory receipt](../outputs/inventory/inventory_run.json) for enumeration and hashing errors. The full local inventory stays outside Git. Partial hashing covers selected files. It cannot certify every byte of a research run.

## Reporting corrections

Use **2026-10-03.v1** when reading frozen N26, N33 or N36 tables. The [published correction notice](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/6d24c42e1cdf47f9b4d0a266cf171fa5dee0c9f2/docs/errata/2026-10-03/README.md) is pinned to the revision referenced from Zenodo. The overlay corrects descriptions without replacing saved scores, statistical test results, notebook outputs or release files.

| Correction | How to read the result |
|---|---|
| E01 · T04 and T05 | Ten overall measures use 2,320 paired damaged cases. Structural-affinity correlation includes 300 controls and uses 2,620 cases. Read N21’s `paired_case_count` for each measure. The registry count describes coverage. The means give each applicable case equal weight. |
| E02 · N26 and T10 | Eleven Friedman tests and 66 paired contrasts use four canonical damage types on 300 paintings, or 1,200 cases. Each method contributes one median per painting. The 44 quality/runtime associations use 2,320 damaged cases across all four experimental branches, reduced to painting medians per method. T10 summarises those associations in eleven rows. |
| E03 · T15 | SDXL scheduled 35 cases across 30 paintings. It completed 24 cases across 19 paintings. One timed out and ten never started. Their absence describes compute coverage. |

For a paired contrast, the estimate and bootstrap interval describe a **median** difference. The sign-flip statistic uses the **mean** difference. A positive direction-adjusted difference favours the first method. The paired test does not provide a p-value for the median.

Follow the [field-level ledger](errata/2026-10-03/correction_ledger.csv) from `original_row_id` to its replacement. Substitute each corrected row once. Appending it would double-count an observation.

- [78 corrected thesis rows](errata/2026-10-03/corrected_thesis_rows.csv) cover 44 T04, eleven T05, 22 T10 and one T15 row.
- [77 corrected statistical rows](errata/2026-10-03/corrected_statistical_rows.csv) and [four complete LaTeX tables](errata/2026-10-03/corrected_latex_tables.csv) preserve the numerical results.
- [Statistical verification](errata/2026-10-03/statistical_verification.json), [case examples](errata/2026-10-03/framework_examples.json) and [source hashes](errata/2026-10-03/verification.json) record the underlying checks.

The original correction reproduced the eleven Friedman results from saved scores. It traced the paired procedures and runtime correlations to source. The later checker adds the paired point estimates and mean statistics. Neither check repeats model inference. The [correction builder](../tools/build_reporting_errata.py) writes exports. Run it only in a separate reproduction workspace when regenerating the overlay.

## Provenance exceptions

| Record | Evidence and remaining limit |
|---|---|
| [N29 manifest](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/n35_n29_manifest_discrepancy.md) | The explanation and neighbour tables, 24 figures, report and validation table matched their recorded checksums. The later manifest digest could not be reconstructed. This limits packaging traceability. |
| [N35 deployment](../outputs/35_dashboard_and_deployment_validation/reports/deployment_readiness.md) | The saved notebook differs from its recorded source hash. The exact executed source remains unresolved. [Four dependency warnings and ten unmeasured checks](../outputs/35_dashboard_and_deployment_validation/validation/dashboard_checks.csv) remain open, including environment, browser, performance and deployment qualifications. |
| [N36 package](../outputs/36_supervisor_publication_reproducibility_package/reports/reproducibility_appendix.md) | The closeout recorded 859 passes, zero blockers and 16 warnings. The 16 include the 14 from N35 and both hash discrepancies above. An independent end-to-end rerun remains unverified. |
| D03 and D04 | Both runs record the same unavailable workflow guide. The November investigation verified 31 D03 scientific files, the D03 index and all 14 D03 and 428 D04 artifact records. The remaining gap concerns the exact instructions available at execution. |

The historical guide had SHA-256
`112c94ce90599e119a812af491216f3b2ae6df4f56d81e0a22241472d4601e22`.
The November 17 investigation found no match among 83 committed revisions checked
with both LF and CRLF endings. The completion tests use a temporary documentation
fixture. They cannot recover that input. See the [original investigation](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/a1e78ea39d46b7e7d5c13eea6944b17ab00d573c/docs/provenance_exceptions.md)
for the scope of those checks.

## Historical documents

The [pre-consolidation checkpoint](https://github.com/Rahul-DS25M008/painting_restoration_eval/tree/5f161f2fb7b2fa08266c321530e68492330e4295/docs/) preserves the full documentation set under tag `study-docs-pre-consolidation`, commit `5f161f2fb7b2fa08266c321530e68492330e4295`. The [original](proposal/Rahul_Thesis_Proposal.docx) and [final](proposal/Rahul_Thesis_Proposal_Final.docx) proposals remain at their original paths as experiment inputs. Use the checkpoint for older material.

| Records | Preserved copies |
|---|---|
| Planning and dependencies | [Notebook roadmap](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/final_notebook_roadmap.md) · [Evidence audit](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/evidence_dependency_audit.md) · [Scratch prompt contract](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/notebook_11_scratch_prompt_ablation_contract.md) · [SDXL scope](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/notebook_12_partial_evaluation_contract.md) |
| Submissions | [Intermediate review](https://github.com/Rahul-DS25M008/painting_restoration_eval/tree/5f161f2fb7b2fa08266c321530e68492330e4295/docs/presentations/data_engineering/) · [Proposal slides](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/proposal/Rahul_Thesis_Proposal_Presentation.pdf) · [Supervisor walkthrough](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/supervisor/Supervisor_Dashboard_Walkthrough_Controlled_300.pdf) · [Completion brief](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/supervisor/Study_Completion_and_Review_Brief.pdf) |
| Background | [Annotated literature](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/literature_reference_log.md) · [Defence questions](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/notebook_revision_and_defence_qa.md) · [Design decisions](https://github.com/Rahul-DS25M008/painting_restoration_eval/tree/5f161f2fb7b2fa08266c321530e68492330e4295/docs/dashboard_design_finalists/) |

Older notebook cells and producer configurations still name documents that existed at execution. For a historical run, use its own recorded revision whenever possible. To inspect the final pre-consolidation tree, run `git worktree add --detach ../study-history 5f161f2fb7b2fa08266c321530e68492330e4295`. A shallow clone may first need `git fetch --unshallow origin` and `git fetch origin tag study-docs-pre-consolidation`.

For a current checkout, `python tools/study_documents.py verify` checks that all 70 retired documents can be read from the pinned commit. It also checks any copies present locally and verifies the five N34 contracts against the hashes in [dashboard_assets.yaml](../config/evaluation/dashboard_assets.yaml). Install PyYAML first. If a historical workflow needs the retired paths together with newer code, use **a separate disposable checkout** and run `python tools/study_documents.py restore` there. It writes missing documents as untracked files, refuses conflicting copies and leaves existing files intact. For the five N34 contracts it uses the exact input bytes at `f32bdfe01d0b4f4b71ac367a1385c478622c5c34`. The later guides contain additional notes and differ from those hashes. Refresh the inventory in that disposable workspace before using path-based checks. Keep those files out of new commits. The checkpoint cannot recreate an unavailable execution-time input. N36 retains dated source paths for its copied documents. Use the original release revision for its historical package. Current administrative links point to the consolidated guides and can change configuration file hashes even though experiment settings are unchanged.

### Museum validation

The historical `check_*_freeze.py` scripts compare their checkout with a single design snapshot. Later changes to navigation, transport and wording cause differences on current main. For the original rooms, see [Model Gallery](https://github.com/Rahul-DS25M008/painting_restoration_eval/commit/a2bf09e882a6f9f203105875af75c179e1d070de), [Stability Lab](https://github.com/Rahul-DS25M008/painting_restoration_eval/commit/d685601c0b5aac4c805b72ba91462faa4b3916ea), [Trustworthiness](https://github.com/Rahul-DS25M008/painting_restoration_eval/commit/8f0c3a44190aae8097c16382bcae63870822b0f6), [Focused Portrait](https://github.com/Rahul-DS25M008/painting_restoration_eval/commit/b560727635972fd392ce73324eb01b7af45d22e7) and the [Archive and initial tour](https://github.com/Rahul-DS25M008/painting_restoration_eval/commit/cf64ab2b4e8b3b90598dbd4b3b6a7ee983eb35f8). The initial tour’s eleven hashes match. In the later tour records at `74f93a2d` and `322df09d`, the entry for `streamlit_app.py` differs from the file at those commits. This is a presentation provenance limitation.

For current regression checks, run `python -B -m unittest tests.test_n35_batches3_5_cells tests.test_n35_batches6_9_cells tests.test_publication_freeze_delta`. The N35 checks apply the recorded changes to the earlier room baselines. Only retired documentation can be read from the pinned Git snapshot when absent. Existing local files take precedence, so edits still face the hash checks. Code, configuration and media must be available locally.

## Zenodo release

[Controlled-300 v1.0.0](https://doi.org/10.5281/zenodo.23092185) was published on 2 October 2026 from commit `2378961a8accb2ecde610ed60428879e8f52a8a8`. The [public receipt](../config/publication/zenodo_published_record.json) records the fifteen filenames, sizes and checksums. The publication check compared the public metadata and MD5 values with the local upload set. No independent full download or reproduction was performed. D03 and D04 are outside this release.

1. Download the eight parts of `controlled-300-v1.0.0-research-artifacts.zip`, numbered `.001` through `.008`, and the seven companion files. Follow `REASSEMBLE.txt` and `SPLIT_MANIFEST.json`.
2. Concatenate the parts in numerical order. They form one ZIP64 archive of **40,522,491,399 bytes**.
3. Before extraction, check the SHA-256 digest against `3ee4f9266477213521cdd4f877c71140360125fa9d0f5badb7fb1712c701a562`. Check the contents against `RELEASE_MANIFEST.json` and read `RELEASE_ADDENDUM.txt` and `RIGHTS_AND_REUSE_NOTICE.txt`.

During preparation, 23 diagnostic PNGs were recovered byte-for-byte from pinned evidence. The [release history](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/zenodo_publication.md) records those checks. The October 3 description update linked the corrections without changing the files. Cite the [version DOI](https://doi.org/10.5281/zenodo.23092185) for this snapshot and identify later code by commit. The [all-versions DOI](https://doi.org/10.5281/zenodo.23092184) groups releases.

For supervisor review, distribute the full [N36 output directory](../outputs/36_supervisor_publication_reproducibility_package/) including its reports and indexes. Its bounded review package omits bulk artifacts, weights and environments. It cannot replace a full research checkout.

## Museum monitoring

The [Cloudflare Worker](../tools/streamlit_scheduler/worker.mjs) dispatches the [availability workflow](../.github/workflows/streamlit-availability.yml) on `main`. Cloudflare controls the schedule independently of Git pushes.

- Deploy the Worker with a repository-scoped token allowing Actions write access. Store its raw value in the Worker secret `GITHUB_TOKEN`. Never place credentials in the repository or logs.
- Keep one recurring UTC cron trigger, `*/30 * * * *`. Confirm a scheduled invocation in Cloudflare and the corresponding [GitHub run](https://github.com/Rahul-DS25M008/painting_restoration_eval/actions/workflows/streamlit-availability.yml). A manual run checks the workflow alone.
- After rotation, deploy the updated secret and check the next scheduled dispatch before revoking the old token. Remove the trigger to stop automatic checks. See the [original operations guide](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/tools/streamlit_scheduler/README.md) for troubleshooting.

The [browser checker](../tools/check_streamlit_availability.py) tries the public museum first. After a navigation or readiness failure within the two-minute primary budget it can use the same deployment’s `/~/+/` route. Both share a ten-minute browser budget. A fallback pass carries a warning. Visible application exceptions remain failures. Inspect the summary for the route, decoded images, room navigation and checks of Case Explorer, the supplementary entrances and physical repair controls. A pass covers the sampled interactions. It cannot establish continuous availability.

### Academy publication

Edit [source.html](academy/source.html), then run `python tools/build_academy.py` and `python -B -m unittest tests.test_academy`. Commit the source and [export](academy/index.html) together. The [Pages workflow](../.github/workflows/academy-pages.yml) publishes the single HTML file on relevant changes to main, with a two-megabyte limit. It runs separately from Streamlit. After publication, check the two physical chapters, figures, question feedback and retained progress.

## Image credits and reuse

The [project licence](../LICENSE) covers original code and research material within the rights held. The [physical source register](../data/raw/real_damage/metadata/approved_sources.json) retains creators, page URLs, acquisition hashes, source revisions and licence links. The table summarises the source records for the selected cohort.

| ID | Source | Source-image reuse statement |
|---|---|---|
| rd001 | Portrait of Antonio van Diemen | Public domain, as recorded by Commons |
| rd002 | Diotti, Antigone before restoration | Public domain, as recorded by Commons |
| rd003 | Pasini, Horse pasture in Algeria | Public domain, as recorded by Commons |
| rd004 | Garden fresco, House of the Golden Bracelet, photo Tyler Bell | CC BY 2.0 |
| rd005 | Landscape with maritime villa, photo BeakheadIntrados | CC BY-SA 4.0 |
| rd006 | Cubiculum wall, Boscoreale, The Metropolitan Museum of Art | CC0 Open Access |
| rd007 | Malevich, Black Square | Public domain, as recorded by Commons |
| rd008 | Master of the Fertility of the Egg, Watermelon Regatta | Public domain, as recorded by Commons |
| rd009 | Rubens, Tarquinius and Lucretia, damaged state | Public domain, as recorded by Commons |
| rd010 | Hidaka Yasunori, Nude before restoration | Public domain, as recorded by Commons |

Retain Tyler Bell’s credit and [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) for rd004. Credit BeakheadIntrados and retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for rd005 and its adaptations. Identify modifications for both, including the selected digital repairs. The metadata for rd006 records an additional image of Met object 247017. The acquisition digest identifies the local bytes. D03 drops the fully opaque alpha channel of rd010 in memory while preserving RGB and ICC information.

The Research Archive shelf includes an original dragon and unofficial illustrations of Leto II from Dune and Azhdaha based on the [Stone Dragon reference](https://game8.co/games/Genshin-Impact/archives/355558). These are decorative assets. The [original credits](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/streamlit_assets/rooms/archive_portraits/README.md) and [tour media record](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/streamlit_assets/museum_visit/media/README.txt) identify their provenance. The tour video and poster illustrate the interface.

For Genshin Impact decorative elements, **© All rights reserved by COGNOSPHERE**. Other properties belong to their respective owners. This independent project is unaffiliated with COGNOSPHERE and HoYoverse and has no endorsement from either. The [October 7 record](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/zenodo_publication.md#genshin-impact-policy-guidance--2026-10-07) documents a referral to general guidance. Project-specific permission remains unresolved. Third-party characters and embedded copies remain excluded from the project’s software and research licences.
