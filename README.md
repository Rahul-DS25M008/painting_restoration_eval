# Trustworthy Evaluation Framework for AI-Assisted Painting Restoration

https://github.com/user-attachments/assets/b8f4f687-5af0-430b-b4f2-87c7ef6423a4

[Explore the museum](https://fhtw-painting-restoration-main.streamlit.app/) · [Restoration Evidence Academy](https://rahul-ds25m008.github.io/painting_restoration_eval/) · [Study and methods](docs/study.md) · [Reproducibility](docs/reproducibility.md) · [Zenodo v1.0.0](https://doi.org/10.5281/zenodo.23092185)

**A restoration can look convincing and still be wrong. How should we evaluate it?**

This master's thesis examines how to tell what an inpainting method preserved, where it changed a painting and how much the result depends on the damage or the random seed. The framework connects each measurement to the painting, damaged input, repair mask, restoration and settings behind it. The museum lets visitors inspect those connections.

For example, OpenCV Telea gives the highest structural similarity on a small loss in Van Gogh’s *Madame Roulin and Her Baby*. LaMa preserves finer detail around the forehead and hands and has lower perceptual and colour error. On Sargent’s *Madame X*, several measures agree on LaMa even though its reconstruction of the torso looks blurred. [See the two comparisons and their selection rules](docs/study.md#case-evidence).

## Three connected studies

| Study | Completed scope | Inspect the evidence |
|---|---|---|
| **Controlled-300 benchmark** | 300 paintings, 60 in each of five categories. Simulated damage leaves a known reference for comparison. | [Museum](https://fhtw-painting-restoration-main.streamlit.app/) · [Evaluation report](outputs/33_final_evaluation_report/reports/final_evaluation.html) |
| **Focused portrait audit (D02)** | 60 portraits screened. 45 matched hand and control cases from 20 paintings reuse existing benchmark restorations. | [Portrait room](https://fhtw-painting-restoration-main.streamlit.app/?room=focused_portrait_review&return_room=study_design) · [Audit report](outputs/d02_portrait_skin_tone_and_hand_restoration_audit/reports/portrait_skin_tone_and_hand_audit.html) |
| **Physical damage study (D03 and D04)** | Ten separate paintings, two per category. 40 primary restorations and ten four-seed groups. The original missing content is unknown. | [Physical damage room](https://fhtw-painting-restoration-main.streamlit.app/?room=physical_damage_study) · [Preparation](outputs/d03_real_damage_dataset_preparation/reports/real_damage_dataset.html) · [Restoration report](outputs/d04_real_damage_restoration_and_evaluation/reports/real_damage_evaluation.html) |

Open **Study Design** to reach both supplements. **Trustworthiness** also links to the portrait audit. The physical cases stay separate from the benchmark.

## What was compared?

The 3,425 registered cases include four experiments. Each of the four principal methods received the same 2,620 eligible cases, generating **10,480 matched primary candidates**. Of these cases, 2,320 contain damage and 300 are unchanged controls.

| Experiment | Registered | Eligible | Design |
|---|---:|---:|---|
| Core comparison | 1,500 | 1,500 | 300 paintings with scratches, small loss, large loss, mixed damage and a control |
| Damage size | 245 | 245 | Seven levels from 2% to 20% on 35 paintings |
| Mask placement and shape | 525 | 525 | 15 variants per painting on 35 paintings |
| Synthetic degradation | 1,155 | 350 | 33 conditions per painting, with a defined repair mask for the eligible subset |

The five categories cover portrait and figure, landscape and nature, architecture and structured scenes, abstraction and surrealism, and high texture and brushwork. The balanced collection has limits. Three institutions supplied 208 paintings and 32 entries lack style or period metadata. Prior exposure of pretrained models to individual works remains unknown.

The comparison uses fixed pipelines. The study did not train or fine-tune the models. D01 compared HINT and MAT before HINT was selected. SDXL completed 24 of 35 scheduled cases across 19 of the 30 scheduled paintings. Its results describe feasibility on that subset. [Review the model choices and overlap checks](docs/study.md#model-selection).

## Research questions and findings

### RQ1 — What does richer evaluation reveal?

Two methods can trade places when the question changes from structural similarity to perceptual detail, colour or boundary continuity. On 1,200 canonical damaged cases, content PSNR and crop SSIM selected the same method 559 times. In **208 of those 559 cases (37.2%)**, crop LPIPS favoured another method. That count measures disagreement among metrics. Human preference remains an open question.

[Metric and region ablation](outputs/28_metric_and_region_policy_ablation/reports/ablation_study.html) · [Checks on saved measurements](docs/study.md#supplementary-checks-on-saved-measurements)

### RQ2 — How do the methods compare?

**LaMa leads most reference measures. Telea leads crop SSIM.** Across 2,320 damaged cases, the mean absolute pixel error inside the mask was 14.83 for LaMa, 17.57 for Telea, 19.16 for HINT and 30.61 for Stable Diffusion. LaMa also had lower crop LPIPS than Telea (0.1292 versus 0.2007), while Telea had higher crop SSIM (0.8632 versus 0.8577). HINT ranked second on crop LPIPS and local DINO correspondence. Stable Diffusion ranked second on crop CLIP and DINOv2 similarity.

![Controlled-300 benchmark summary: separate quality-anchor wins and mean anchor rank](outputs/33_final_evaluation_report/figures/publication/01_benchmark_summary.png)

The figure counts eleven saved metric and region combinations. Masked MAE and mean masked spatial error measure the same scalar quantity. LaMa leads ten of the eleven combinations, or **nine of ten distinct quantities**. Several measures are correlated. The spatial maps add information by locating the errors.

The overall means weight each applicable case equally. The separate statistical comparison gives each of 300 paintings equal weight using four canonical damage types. It detects method differences on all eleven measures, with Kendall’s W between 0.69 and 0.82. On the 35-painting size experiment, LaMa also showed the smallest median increase in masked error as damage grew.

[Model comparison](outputs/21_multi_model_comparison/reports/multi_model_comparison.html) · [Grouped statistical analysis](outputs/26_grouped_and_statistical_analysis/reports/statistical_analysis.html)

### RQ3 — What does repeated generation reveal?

The study compares **1,025 four-seed Stable Diffusion groups**. Each group holds the case, prompt and settings fixed and supplies six candidate pairs. Maps show where the generated details vary.

On the same 300 scratches, the association between pixel variability and reference error was similar for generic and scratch-aware prompts (Spearman ρ of 0.625 and 0.622). The corresponding perceptual correlations were 0.718 and 0.713. A stable reconstruction can still be inaccurate. The study reports empirical variability without assigning probabilities of correctness.

[Matched prompt comparisons and intervals](docs/study.md#rq3-and-comparable-prompt-groups) · [Saved findings](outputs/36_supervisor_publication_reproducibility_package/data/key_findings.json)

### What the supplementary studies add

In D02, all twelve primary method and metric estimates pointed to greater difficulty in hand regions than in matched controls. Ten remained significant after multiple-testing correction. The exploratory lightness analysis found no consistent overall association. Rendered lightness describes image pixels and cannot establish demographic identity.

In D04, Stable Diffusion often produced visually coherent completions. Without a clean reference, the study can inspect seams, preserved content, plausibility and seed variation. It cannot verify the missing original. D04 used painting-specific prompts, which also limits comparisons with generic-prompt benchmark results. Visual findings come from automated inspection with researcher review. No independent expert survey has been conducted.

## Inspect the evidence

The museum reads saved results. Start in **Study Design**, choose a painting in **Case Explorer**, then compare its input, mask and restorations. **Metric Framework** explains the measurement regions. **Model Gallery** and **Stability Lab** show broader results. **Trustworthiness** explains the flags used to prioritise review. **Research Archive** connects the displays to their source records.

The report collection covers 30 selected cases and all 300 paintings. [Pinned case/painting report package on HF](https://huggingface.co/datasets/RahulMaddineni264/painting-restoration-eval-diagnostics/blob/c33bbd87e65fe96f9a81c1c794fd4a70f7226874/report_packages/v1/controlled_300/32_case_and_painting_report_generation/run_0d4ae193602944dda511bf54199105b1/reports/index.html).

Download an HTML report and open it locally to see its figures. For a guided introduction, the [Academy](https://rahul-ds25m008.github.io/painting_restoration_eval/) has 39 chapters, 195 notebook questions, seven synthesis rooms and an 18-question defence recap. Progress stays in the browser.

## Run the dashboard locally

Use Python 3.12 and Git LFS for the repository's retained LFS-managed assets:

```powershell
git lfs install
git clone https://github.com/Rahul-DS25M008/painting_restoration_eval.git
cd painting_restoration_eval
git lfs pull

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Dashboard use needs no GPU. Some images and tables load on demand from external storage. The [reproducibility guide](docs/reproducibility.md) covers experiment environments, saved inputs, regression tests, historical document retrieval, monitoring and known limitations.

## Repository map

| Location | Contents |
|---|---|
| [Study guide](docs/study.md) | Methods, notebook order, statistical populations, case examples and literature |
| [Reproducibility guide](docs/reproducibility.md) | Verification, provenance exceptions, releases, rights and recovery |
| [Proposals](docs/proposal/) | Original and final research plans |
| [Notebooks](notebooks/) · [Implementation](src/restoration_eval/) · [Configuration](config/) | Experiment steps, reusable code and settings |
| [Outputs](outputs/) · [Museum assets](streamlit_assets/) | Retained reports, evidence indexes, manifests and interface assets |
| [Tests](tests/) · [Tools](tools/) | Regression checks, inventory, verification and publication utilities |

## Reporting corrections and citation

Read the frozen N26, N33 and N36 tables alongside the [reporting corrections](docs/reproducibility.md#reporting-corrections). They clarify case counts, statistical populations and SDXL coverage. The original scores and statistical results are unchanged. [Provenance exceptions](docs/reproducibility.md#provenance-exceptions) cover N29, N35 and the historical guide used by D03 and D04.

Maddineni, R. (2026). *Trustworthy Evaluation Frameworks for AI-Assisted Painting Restoration: Controlled-300 Research Artifacts* (v1.0.0). [Zenodo](https://doi.org/10.5281/zenodo.23092185). See [CITATION.cff](CITATION.cff). The October archive predates D03 and D04. Cite the relevant Git commit alongside the DOI for later work.

## Licensing

The [licence and exclusions](LICENSE) apply [MIT](LICENSES/MIT.txt) to original software and [CC BY 4.0](LICENSES/CC-BY-4.0.txt) to original research material within the rights held. Source paintings, photographs, model weights, dependencies and third-party artwork retain their own terms. See [image credits and reuse](docs/reproducibility.md#image-credits-and-reuse) before redistributing material.

<sub>Genshin Impact decorative elements are unofficial fan artwork, excluded from the project's MIT/CC BY grants. © All rights reserved by COGNOSPHERE. Other properties belong to their respective owners. This independent project is not affiliated with or endorsed by COGNOSPHERE or HoYoverse. See the [rights clarification](docs/reproducibility.md#image-credits-and-reuse).</sub>
