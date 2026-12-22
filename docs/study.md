# How the painting restoration study works

[Overview](../README.md) · [Notebook sequence](#notebook-sequence) · [Models](#model-selection) · [Regions and metrics](#measurement-regions) · [Statistics](#statistical-comparisons) · [Audit and physical damage](#supplementary-studies) · [Examples](#case-evidence) · [Sensitivity checks](#supplementary-checks-on-saved-measurements) · [Literature](#reading-guide) · [Reproduction and corrections](reproducibility.md)

A result is interpretable when a reader can identify the source painting, the damage, the candidate, the region measured and the other candidates compared with it. For a known image, a low error indicates agreement with the saved reference. For a photograph of existing damage, that reference is missing. This distinction determines which questions the evidence can answer.

| Research question | Comparison | Evidence to inspect |
|---|---|---|
| RQ1. What do additional regions and metrics reveal beyond PSNR and SSIM? | Compare leaders, inspect local errors and vary the retained measures. | [N28 ablation](../outputs/28_metric_and_region_policy_ablation/reports/ablation_study.html) and [two case studies](#case-evidence) |
| RQ2. How do the methods differ across paintings and damage conditions? | Pair methods on the same input. Separate overall case means from painting-level tests. | [N21 comparison](../outputs/21_multi_model_comparison/reports/multi_model_comparison.html) and [N26 statistics](../outputs/26_grouped_and_statistical_analysis/reports/statistical_analysis.html) |
| RQ3. How does disagreement across completions relate to other diagnostics? | Change only the seed within a group. Compare variability with reference error where a reference exists. | [Matched prompt analysis](#rq3-and-comparable-prompt-groups) and N18, N19 and N22 maps |

The [original proposal](proposal/Rahul_Thesis_Proposal.docx) and [final proposal](proposal/Rahul_Thesis_Proposal_Final.docx) describe intentions. The following sections describe the completed study. The earlier [50-painting pilot](https://github.com/Rahul-DS25M008/painting_restoration_eval/tree/pilot-50-complete) has its own population.

## Notebook sequence

The [41 notebooks](../notebooks/) record what ran. N12A sits alongside N12. D01 is the HINT versus MAT selection study, stored under output number 37. Its decision precedes the full HINT comparison. D02 reuses the benchmark. D03 and D04 use separate photographs. The [Academy](https://rahul-ds25m008.github.io/painting_restoration_eval/) groups D01 and N12A into the N12 lesson.

| Stage | What it produces | How it is used |
|---|---|---|
| N01–02 | Verified artwork metadata, RGB images and painting bounds | Keep the original identifier and exclude padding from content measurements. |
| N03–07 | Canonical masks and damaged inputs, nested losses, alternative masks and synthetic effects | Distinguish the core comparison from the smaller sensitivity experiments. |
| N08 | [Case, eligibility and region definitions](../outputs/08_experiment_contracts_and_region_policy/reports/evaluation_contract.md) | Establish the input and the intended task before generating candidates. |
| N09–12, D01 and N12A | Telea, LaMa, Stable Diffusion, bounded SDXL and selected HINT outputs | Keep the primary candidate, extra prompts, seeds and partial coverage distinct. |
| N13–17, N20 | Classical, perceptual, feature, spatial, local and structural measurements | Join a candidate to its metric and region. Preserve missing or inapplicable values. |
| N18–19, N22 | Repeated-seed values, comparisons and variability maps | N22 extends N11 to the size series and supplies evidence for N23. |
| N21, N23–26 | Matched comparisons, sensitivity to size, placement and degradation, grouped statistics | Choose the case or painting as the unit according to the question. |
| N27–29 | Review flags, ablation studies, rule explanations and visual neighbours | Trace how an observation led to a flag or how conclusions change under another policy. |
| N30–33 | Model cards, compute records, model, case and painting reports, [final synthesis](../outputs/33_final_evaluation_report/reports/final_evaluation.html) | Start with the summary and follow a claim back to the individual record. |
| N34–36 | Museum tables and indexes, deployment checks, [review package](../outputs/36_supervisor_publication_reproducibility_package/package/README.md) | Distinguish the frozen delivery from later additions to the interface. |
| D02 | Annotated portrait study | Compare damaged hand regions with matched areas in the same restorations. |
| D03 → D04 | Physical inputs, masks, restoration candidates and diagnostics | Use the separate physical cohort without reference-based accuracy claims. |

For a specific result, follow the producer’s manifest in [outputs](../outputs/) and its [configuration](../config/). The [coverage record](../config/evaluation/evidence_coverage.yaml) preserves producer relationships. Historical planning references in those files resolve through the [document checkpoint](reproducibility.md#historical-documents).

## Dataset and preprocessing

The controlled dataset contains 300 paintings, with 60 in each of five broad
visual categories.

- abstraction/surrealism.
- architecture/structured.
- high-texture/brushwork.
- landscape/natural.
- portrait/figure.

These are study strata, not independently validated art-historical styles.
Style/period is documented for 268 works and missing for 32. Metadata coverage
is field-specific. Analyses must not convert the balanced visual categories
into general art-historical style effects.

Balancing five operational categories at 60 paintings each does not establish
cultural, chronological, geographic or conservation-condition representativeness.
Cleveland Museum of Art contributes
109 paintings, the Metropolitan Museum of Art 55 and Statens Museum for Kunst
44, together 208/300 (69.3%). These counts come from N01's `artworks.csv`.
Artificial damage supports controlled reference-fidelity evaluation, not
generalization to real conservation conditions. The 32 missing style/period
entries further limit historical subgroup interpretation.

Notebook 02 standardizes each accepted image as a 768 × 768 RGB PNG. It preserves
aspect ratio, pads rather than distorts or center-crops, and records the exact
painting-content bounds. Padding is excluded wherever the declared region
requires painting content. Consumers use the recorded geometry rather than
estimating content from pixel colour.

## Experimental cases

Notebook 08 normalizes four experiment families into a 3,425-row case registry.

| Experiment | Cases | Design and statistical boundary |
|---|---:|---|
| Canonical missing-region damage | 1,500 | 300 paintings × five masks, including 300 identity controls |
| Damage-size sensitivity | 245 | 35 paintings × seven nested area levels. Levels repeat within paintings |
| Mask robustness | 525 | 35 paintings × three fixed family/area groups × five mask variants |
| Synthetic degradation | 1,155 | 35 paintings × 33 procedural conditions. 350 cases have approved masked-removal semantics |

Canonical masks are `zero_control`, `scratch_thin`, `loss_small`, `loss_large`
and `mixed_damage`. Missing pixels are displayed as white in damaged inputs.
this is a controlled encoding, not a claim about the appearance of real damage.
Binary masks use foreground values of 255, with active pixels selected at 128.
Zero controls preserve the clean image exactly.

The damage-size experiment uses nested target levels of 2%, 4%, 6%, 8%, 10%,
15% and 20%. The robustness experiment changes mask placement or geometry while
holding its declared family/area condition fixed. Synthetic degradations model
controlled effects, not physical conservation processes or verified aging.

Model eligibility is explicit for every case–model pair. Binary missing-region
cases are inpainting tasks. Only `water_stain`, `dirt_dust`,
`partial_transparency` and `water_stain_dirt` synthetic cases are eligible as
supplementary masked-removal diagnostics. Blur, tonal change, colour change and
pigment transport are not silently reframed as missing-content restoration.
This yields 2,620 eligible restoration cases per full-coverage method, including 1,500
canonical, 245 damage-size, 525 robustness and 350 synthetic-degradation cases.
Of these, 2,320 have nonzero damage and 300 are identity controls. Eligible-case
coverage and the number of applicable paired measurements are distinct counts.

## Model selection

**D01 / Notebook 37** compared HINT and MAT on 12 paired cases before expansion. HINT led 96 of 108 case-level metric anchors. MAT led six, with six ties. HINT was selected and subsequently evaluated across all 2,620 eligible cases in N12A. The 24 pilot candidates were kept separate, but the same five paintings occur in the benchmark. [Excluding these paintings for all four methods](#hint-selection-and-the-canonical-comparison) left their mean rank order unchanged on each of the 11 canonical measures. [Selection report](../outputs/37_hint_mat_method_selection/reports/method_selection_report.html).

The study used published weights without fine-tuning on the 300 paintings. [Telea](https://research.rug.nl/en/publications/an-image-inpainting-technique-based-on-the-fast-marching-method/) fills pixels from the surrounding image. [Big-LaMa](https://github.com/advimman/lama#places-challenge) uses Places training. The [HINT checkpoint](../config/experiments/hint.yaml) is the authors’ Places2 release. Their [separate face and Dunhuang mural weights](https://github.com/ChrisChen1023/HINT#pre-trained-model) were outside this comparison.

The [SD 1.5 model card](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-inpainting/blob/8a4288a76071f7280aedbdb3253bdb9e9d5d84bb/README.md) describes LAION subsets and inpainting training. The [run configuration](../config/experiments/stable_diffusion.yaml) specifies DDIM, 30 inference steps, guidance 7.5 and strength 1.0. [SDXL](https://huggingface.co/diffusers/stable-diffusion-xl-1.0-inpainting-0.1/blob/115134f363124c53c7d878647567d04daf26e41e/README.md) starts from SDXL base 1.0. The exact images used for its inpainting training are undisclosed. The [source register](../data/raw/metadata/metadata_300.csv) identifies the benchmark works. Reviewing sources and model cards cannot establish which reproductions, crops or copies appeared in pretraining. Artwork overlap remains unverified.

| Method | Role | Validated scope |
|---|---|---:|
| OpenCV Telea | Deterministic classical baseline. Radius 3 | 2,620 cases |
| LaMa through IOPaint | Deterministic pretrained learned baseline | 2,620 cases |
| HINT Places2 | Deterministic learned transformer, selected in separate D01 | 2,620 cases in N12A |
| Stable Diffusion 1.5 Inpainting | Stochastic, prompt-conditioned baseline | 2,620 primary candidates. 8,520 N11 candidates in total |
| SDXL Inpainting | Bounded feasibility/partial-evaluation branch | 24 completed of 35 scheduled cases. 19 paintings represented |

The comparison evaluates fixed restoration pipelines, not architecture in
isolation. Telea, LaMa and HINT operate on the 768 × 768 canvas. Stable Diffusion
uses 512 × 512 inference and returns to 768 × 768 for exact-mask compositing.
Resolution, resizing, mask processing, prompts and generation settings can all
contribute to observed differences. Their individual effects were not isolated
by a matched-resolution experiment. Conclusions concern the recorded pipelines,
not every implementation of the corresponding model families.

Zero controls are identity no-ops. The nonzero restoration branches use exact
mask compositing so active pixels may change while pixels outside the approved
mask remain unchanged. Binary and synthetic masks retain their distinct active
thresholds.

Stable Diffusion uses a fixed generic primary prompt and seed 2026 for the
2,620-case comparison. Its additional N11 candidates support contextual prompt
tests, four-seed uncertainty and a paired scratch-aware prompt experiment. The
formal scratch experiment contains 2,400 outcomes from 300 paintings × four seeds ×
two prompt arms. Seeds are repeated observations within paintings, not 1,200
independent paintings. Prompt sensitivity is not seed uncertainty.

Notebook 22 owns another 735 Stable Diffusion candidates—seeds 2027–2029 for
the 245 damage-size cases. They extend uncertainty coverage without altering N11.
The four full methods contribute 10,480 matched primary candidates. The
13,879-candidate reporting/dashboard population is a validated downstream
selection, distinct from every candidate ever generated. “Approved” means
eligible for the declared analysis, not approved restoration quality.

SDXL scheduled 35 cases across 30 paintings. 24 cases across 19 paintings
completed and passed technical validation, one timed out and ten were not started
after the budget/timeout guard. One seed per completed case cannot support
seed-uncertainty estimates. Runtime or hardware limitations are not image-quality
failures. D01's 12 paired HINT/MAT cases and the supplemental D02 portrait audit
remain separate studies, not additions to the main comparison population.

## Measurement regions

`src/restoration_eval/regions.py` is the only authoritative region
implementation. Notebook 08 registers eleven regions.

- `full_image` and `content_region`.
- `masked_region` and `mask_bbox_crop`.
- `inner_boundary_band`, `outer_boundary_band` and symmetric `boundary_ring`.
- `outside_mask_content` and `outside_boundary_ring`.
- `degradation_support`.
- `patch_window`.

The mask-bounding-box crop uses local spatial context. The configured margin is
eight pixels. Boundary bands use the configured three-pixel width. Full-image
results can be dominated by unchanged content, masked pixels can lose spatial
structure, and boundary/outside regions answer different questions. Therefore,
region choice is part of each metric's definition, not a display preference.

SSIM, LPIPS, CLIP and DINOv2 operate on contiguous image-like regions such as
content or mask-bounding-box crops. They are not forced onto sparse masked-pixel
sets. Colour, pixel-error, spatial-map and seam measures use irregular regions
where their mathematical contract permits it.

## Evidence families

No individual measure is treated as restoration ground truth. The framework
keeps each evidence family separate.

- **Classical fidelity** — MSE, MAE, PSNR and SSIM relative to the clean image.
- **Perceptual similarity** — LPIPS on contiguous regions.
- **Feature similarity** — global and local CLIP and DINOv2 relationships.
- **Spatial diagnostics** — damaged/restored error, signed improvement, worsened
  pixels and outside-mask change, with inspectable maps.
- **Local consistency** — texture descriptors and maps, colour differences,
  chroma-aware evidence, boundary gradients, orientations and seam diagnostics.
- **Semantic/structural proxies** — local feature agreement, layout, affinity and
  outside-context change. These are not object, face, anatomy or iconography
  detectors.
- **Empirical diffusion uncertainty** — image-space and pairwise disagreement
  across repeated candidates with fixed case, prompt and configuration.
- **Operational evidence** — runtime, hardware, failures, retries and scalability
  projections, clearly separated from observed execution.

Texture and directional-gradient measures are brushstroke proxies only. CLIP and
DINOv2 are general pretrained representations, not conservation-specific human
ratings. CIEDE2000 and related colour evidence quantify controlled digital colour
differences. They do not establish pigment chemistry or physical treatment
suitability.

## Eleven comparison measures

The main four-method comparison retains eleven metric–region anchors.

| Evidence family | Anchor |
|---|---|
| Classical | Masked-region MAE |
| Structural | Mask-bounding-box SSIM |
| Perceptual | Mask-bounding-box LPIPS |
| Feature | Mask-bounding-box CLIP cosine similarity |
| Feature | Mask-bounding-box DINOv2 cosine similarity |
| Spatial | Masked-region mean restored error |
| Texture | Mask-bounding-box 95th-percentile local texture error |
| Colour | Masked-region mean CIEDE2000 difference |
| Seam | Boundary-ring gradient mismatch |
| Semantic/local feature | Mask-bounding-box mean local DINOv2 similarity |
| Structural affinity | Content-region reference-affinity map correlation |

Metric direction is retained for every anchor. Anchor wins count how many
saved anchors a model ranks first on. Mean anchor rank describes its average
position across those same anchors. These are not counts of independent evidence
or a combined quality score. Masked MAE and masked mean restored spatial error
are the same scalar quantity apart from numerical precision. The spatial maps
add localization, but their regional mean is not independent confirmation.
Other anchors may also correlate. Individual metric values and the paired
analyses support interpretation of the retained 10/11 LaMa result.
Removing the duplicated MAE/spatial-error scalar gives nine LaMa wins among
ten distinct scalar quantities. Telea leads crop SSIM. Distinct does not mean
statistically independent.

Runtime and uncertainty are excluded from quality voting. The core coverage is
2,620 cases and four methods. A separate matched five-method view covers the
24 completed SDXL cases. The legacy identifiers `core_three_model` and
`sdxl_four_model_subset` remain unchanged for schema continuity.

For the saved N21 overall anchor rows, ten anchors have 2,320 paired nonzero
cases. Content-region structural-affinity correlation has 2,620 paired cases,
including controls. N33's T04/T05 blanket nonzero scope and coverage-based
denominator therefore require the
[documented correction](reproducibility.md#reporting-corrections).
Use N21's `paired_case_count` for each measurement, not `population_case_count`.

## Repeated completions

Repeated-candidate stability analysis requires exactly seeds 2026–2029 within
a fixed case, prompt and configuration.

- N18 covers 780 canonical prompt-specific groups—480 generic and 300 scratch-aware—
  containing 3,120 candidates and 4,680 unordered seed pairs.
- N22 covers 245 damage-size groups, using 245 N11 seed-2026 candidates and 735 new
  candidates, with 1,470 unordered seed pairs.
- Together they cover 1,025 complete groups, each with four seeds and six pairs.

The transparent disagreement components include per-pixel RGB standard deviation, pairwise
RGB MAE/RMSE, LPIPS distance and CLIP/DINOv2 cosine distance. N18 also joins
reference, perceptual, feature, texture, colour and seam evidence into a
780-row association-ready table. Generic-prompt associations include 480
groups across 300 paintings. The scratch-aware arm includes 300 scratches only.
Use [like-for-like scratches](#rq3-and-comparable-prompt-groups)
when discussing differences between prompt arms. The study evaluates each association separately. Calibrating confidence would require additional data and assumptions.

N19 stores raw numeric maps and visual overlays for N18's 780 groups. N22 owns
the 245 damage-size groups' maps. High variability identifies less stable areas where
repeated candidates disagree and closer inspection may be useful. Low
variability shows consistency, not correctness. Associations with other
restoration-quality diagnostics describe complementary evidence rather than a
validated error detector. Telea, LaMa and HINT are deterministic, so their later
analyses use robustness or sensitivity terminology instead of artificial
uncertainty values. SDXL has insufficient seed coverage.

## Statistical comparisons

Comparisons are case-paired whenever models share the same case. Repeated masks,
seeds, prompts and cases nested within paintings are not treated as independent
paintings. Focused extension experiments support within-study trajectories
and sensitivity descriptions, not independent category effects.

N21's overall summaries average applicable paired case-level rows. They are
case-weighted descriptions of the evaluated benchmark mixture, not equal-weight
painting averages. Paintings included in extension experiments contribute more
cases. N26's painting-level inferential analyses are separate and must not be
presented as the same estimator. The [supplementary checks](#supplementary-checks-on-saved-measurements)
use existing scores to examine H1, the D01 selection overlap, SD seed choice and
matched scratches. These descriptive checks were conducted after the original analysis.

N26's eleven Friedman tests and 66 paired-model contrasts use only
the 1,200 nonzero cases from `canonical_missing_region` (300 paintings, each with
`loss_large`, `loss_small`, `mixed_damage` and `scratch_thin`). For each anchor
and method, the median of the four direction-adjusted case values is computed
within each painting. These form 300 equally weighted painting blocks, with
one observation per method per block. The four methods are Telea, LaMa, HINT
and primary generic-prompt Stable Diffusion (seed 2026). Identity controls,
extension cases, other prompts, repeated seeds and SDXL are excluded.

The paired contrast uses the difference between two methods' direction-adjusted
painting medians. A positive value favours the first method. The reported estimate
and its bootstrap interval describe the **median paired difference**. The sign-flip
test uses the **mean paired difference** as its statistic. Report these separately.
The saved p-value cannot be interpreted as a test of the median. The omnibus
Friedman test detects differences among methods without identifying which pairs differ.

The 44 quality/runtime associations use 2,320 nonzero
cases across canonical damage (1,200), damage-size sensitivity (245), mask
robustness (525) and eligible synthetic degradation (350). Quality and runtime
are separately summarized by their within-painting/model medians, then correlated
across 300 equally weighted paintings per method. Paintings outside the extension
subset have fewer constituent cases. T10 summarizes these as eleven rows, each
containing four model-specific associations. The original N26 export mislabeled
the canonical tests as all-branch results. See the
[E02 correction](reproducibility.md#reporting-corrections).

Downstream analyses preserve metric disagreement and include, where their
contracts apply.

- damage-size trajectories using target and realized damaged fraction.
- input-mask robustness across matched variants.
- synthetic-degradation behavior on eligible effect families.
- grouped effects, paired contrasts, effect sizes, uncertainty intervals and
  multiple-testing correction.
- leave-one-painting-out or other declared stability checks.
- metric/region/threshold ablation.
- prompt-arm comparisons without best-seed selection.

Descriptive results remain descriptive when sample size, nesting, corrected
tests or metric disagreement do not support stronger inference. No universal
damage threshold, model ordering or combined score is retained.

## Review flags and explanations

Notebook 27 assigns rule-derived flags and failure categories from available
computational evidence. These rules prioritize review. They are not expert
annotations, objective failure truth, calibrated risk or conservation decisions.
Consequently, the proportion of candidates with review flags is not an
objective model-failure rate. Counts must retain their declared candidate
population, available evidence and rule applicability.

Notebook 29 provides rule traces, counterfactual “what would change the flag”
explanations, and CLIP/DINOv2 neighbor retrieval. Retrieval supplies visual or
semantic context, not restoration correctness or historical proof. Complete
case catalogs retain source evidence and paths even though reports display a
smaller deterministic selection.

## Supplementary studies

### D02 — Hand regions in portraits

The completed audit screened all 60 portrait-category paintings, recorded 91 reviewed anatomical annotations and compared **45 hand/control cases from 20 paintings**. It reuses existing restorations and matches damaged hand regions with similarly sized non-anatomical regions in the same case. All 12 primary method–metric estimates indicated greater hand difficulty. Ten remained significant after multiple-testing correction. There was no universal method winner.

The separate rendered-lightness analysis used 30 painting profiles and ten context pairs and found no consistent overall association. Rendered lightness is an image measurement, not race or identity. Automated visual inspection, with model identities masked and researcher review, recorded anatomical defects in 25 of 32 selected candidates. Independent experts did not rate these images. D02 passed **99/99 validation checks**.

The [illustrated audit](../outputs/d02_portrait_skin_tone_and_hand_restoration_audit/reports/portrait_skin_tone_and_hand_audit.html) gives the annotations and comparisons. A painting can contribute multiple cases. Treating every case or seed as a different person or artwork would overstate the sample size.

### D03 and D04 — Existing physical damage

**D03** prepared ten photographs of physically damaged paintings, two per operational category, with recorded sources and reuse conditions, the existing 768-pixel preprocessing, reviewed repair masks and 512-pixel SD mask checks. The masks identify selected repair targets rather than every visible defect. Preparation passed **379/379 checks**.

**D04** used the same Telea, LaMa, HINT and Stable Diffusion adapters to produce **40 primary restorations**. Ten primary SD results and 30 additional SD candidates form ten four-seed groups, each with a fixed painting-specific prompt. Evaluation combined case-level visual inspection, outside-mask preservation, boundary diagnostics, seed variability and ten saved controlled comparators. D04 passed **404/404 checks**.

Stable Diffusion often produced visually coherent completions in the selected cases, but **there is no clean reference to establish recovery of the missing original content**. Visual observations are automated inspection with researcher review, not expert ratings. Outside-mask preservation is enforced by compositing. It provides no evidence of better reconstruction inside the mask. Physical and controlled comparisons are descriptive, particularly because their SD prompts differ. The illustrated report retains both successful-looking repairs and visible flaws.

In the [preparation report](../outputs/d03_real_damage_dataset_preparation/reports/real_damage_dataset.html), compare the original damage to the selected mask before inspecting the repair. Damage outside that mask remains in the output by design. In the [restoration report](../outputs/d04_real_damage_restoration_and_evaluation/reports/real_damage_evaluation.html), look for continued contours, abrupt transitions and invented detail. Compare the four [prompt-controlled seeds](../config/experiments/real_damage_sd_prompts.yaml) on the same painting. A known-reference metric on a synthetic comparator cannot serve as a score for a physical repair.

## Case evidence

These examples use saved Controlled-300 measurements, not new restorations or
retrospective expert labels. The full candidate identifiers, all four methods'
values and exact metric-row identifiers are in the
[machine-readable evidence](errata/2026-10-03/framework_examples.json).

### 1. Additional measures separate a tie

In N28, `only_classical` retains masked MAE and crop SSIM. LaMa
wins MAE and Telea wins SSIM, producing `lama|opencv_telea` under the saved
family-balanced comparison policy. `complete_approved_framework` retains eleven
anchors across ten families and produces `lama`. This is an aggregate comparison,
so no single case or candidate ID applies.

The exact N28 source rows are `ablation_1ac0cd489f68a3d6d826` (classical only)
and `ablation_07676bcaa7871b5746bc` (complete framework), in
[`ablation_results.csv`](../outputs/28_metric_and_region_policy_ablation/metrics/ablation_results.csv).
Their 2,620-case count describes coverage. Ten constituent anchors use 2,320
nonzero cases, while structural affinity includes 300 identity controls. The
policy outcome is not a universal quality score or independent evidence that
the richer policy is always correct. MAE and mean spatial error are equivalent
scalars. Family labels do not make them independent measurements.

### 2. A high structural score hides a relative perceptual disadvantage

Case `canonical__p009__loss_small` uses candidate `candidate__opencv_telea__canonical__p009__loss_small__c00`.

| Method | Crop SSIM ↑ | Crop LPIPS ↓ | Masked MAE ↓ | Masked CIEDE2000 ↓ |
|---|---:|---:|---:|---:|
| Telea | **0.95848** | 0.04945 | 22.92087 | 9.35715 |
| LaMa | 0.95719 | **0.01582** | **18.74647** | **8.08399** |
| HINT | 0.95073 | 0.02097 | 22.00343 | 9.55205 |
| Stable Diffusion | 0.94595 | 0.03955 | 28.31119 | 11.14451 |

SSIM alone places Telea first with a high score. Adding LPIPS shows Telea last
among these four candidates, with approximately 3.13 times LaMa's LPIPS error.
LaMa also has lower masked pixel and colour error. Thus “highest SSIM” does not
mean “best on perceptual or colour fidelity.” This is a measured relative
disadvantage, not an asserted visual defect or expert rejection threshold.

Of the 1,200 canonical nonzero cases, the eligible candidates had
SSIM ≥ 0.9, SSIM rank 1 and LPIPS rank 4 within the four primary methods. The example is
the first case and candidate in lexicographic order among 82 qualifying candidates. The threshold is an illustrative selection rule, not a validated
quality-acceptance threshold. Stable Diffusion uses its preselected generic
prompt, seed 2026. No best-seed search was used.

### 3. Additional measures confirm the original ordering

Case `canonical__p002__loss_large` uses candidate `candidate__lama__canonical__p002__loss_large__c00`.

| Method | Crop SSIM ↑ | Crop LPIPS ↓ | Masked MAE ↓ | Masked CIEDE2000 ↓ |
|---|---:|---:|---:|---:|
| LaMa | **0.79148** | **0.23599** | **24.03544** | **9.21658** |
| Telea | 0.77649 | 0.32379 | 28.82129 | 11.01603 |
| HINT | 0.69014 | 0.33641 | 31.84892 | 13.00569 |
| Stable Diffusion | 0.69063 | 0.28219 | 34.36687 | 13.77354 |

LaMa wins both SSIM and LPIPS, and the added masked pixel/colour measurements
agree. Here, additional evidence corroborates the simpler ordering rather than
changing it. Agreement among metrics still does not establish historical
authenticity.

The selection takes the first canonical nonzero case ID/candidate ID in lexicographic
order with both SSIM rank 1 and LPIPS rank 1 (416 qualifying candidates).
Ranks use the minimum rank for ties. Neither example estimates how frequently
a trained conservator would change a decision.

### Traceability

The case examples use the same saved measurement sources underlying N21, including
N13 `classical_metrics.csv` (SSIM and MAE), N14 `lpips_metrics.csv`, and N17
`local_consistency.csv` (CIEDE2000). The linked JSON lists each exact source
path and row ID for all sixteen measurements per example. Input SHA-256 hashes
and the deterministic selection implementation are recorded in the
[errata verification receipt](errata/2026-10-03/verification.json) and
[`build_reporting_errata.py`](../tools/build_reporting_errata.py).

## Supplementary checks on saved measurements

These are post hoc checks on the recorded outputs. They preserve the original
hypotheses, candidate selections, primary tables and [reporting corrections](reproducibility.md#reporting-corrections).
The [verification script](../tools/verify_study_evidence.py) reads local CSVs
without loading model weights or creating new restorations. Run it from the
repository root in the experiment environment with the saved evidence available.
A Git-only checkout omits bulk CSVs. Use the [publication manifest](../outputs/inventory/external_artifact_publication.csv)
to locate missing files by `local_relative_path`, and verify their SHA-256 digests
before placing them at the recorded paths.

```powershell
$env:PYTHONPATH = Join-Path $PWD 'src'
.\.venv\Scripts\python.exe -B -m tools.verify_study_evidence
```

The check matches all 44 overall N21 anchor means, reconstructs the eleven
canonical Friedman statistics, p-values and Kendall's W, and checks the median
estimates and mean test statistics for all 66 corrected N26 paired contrasts.
It does not rerun the original randomisation tests or recompute adjusted p-values.

### H1 and the two conventional metrics

H1 names PSNR and SSIM. The [N26 correlation table](../outputs/26_grouped_and_statistical_analysis/metrics/metric_correlations.csv)
pairs content-region PSNR with crop SSIM. Across the 300 painting medians,
their Spearman correlations range from 0.407 for Stable Diffusion to 0.696
for LaMa. This describes association within each method. The MAE and SSIM
ablation in N28 answers a separate question.

To check what additional evidence reveals **within a case**, compare the four
primary reconstructions of the same damage. Take each metric's unique best
value, maximising PSNR and SSIM and minimising crop LPIPS. Use the
[N13 classical scores](https://huggingface.co/datasets/RahulMaddineni264/painting-restoration-eval-diagnostics/blob/fd9e5ebbe308938bfbdb9ebc7d7bbf20189da828/outputs/13_classical_metrics/metrics/classical_metrics.csv)
and [N14 perceptual scores](../outputs/14_lpips_metrics/metrics/lpips_metrics.csv).
Each painting contributes one case per row.

| Damage | Cases | PSNR and SSIM choose the same method | Of those, LPIPS chooses another |
|---|---:|---:|---:|
| Thin scratch | 300 | 181 | 76 |
| Small loss | 300 | 167 | 63 |
| Large loss | 300 | 96 | 35 |
| Mixed damage | 300 | 115 | 34 |
| **Total** | **1,200** | **559** | **208** |

There were no ties for the classical leaders or for LPIPS within those 559 cases.
Crop LPIPS favoured another method in **208 of 559 agreements (37.2%)**.
Using crop PSNR instead of content PSNR gave the same counts in each row.
The other 641 cases already divided PSNR and SSIM. The 1,200 cases share 300
paintings. These counts describe disagreement between measurements. Whether
readers make better decisions with the additional evidence remains untested.

### HINT selection and the canonical comparison

[D01 selection](../outputs/37_hint_mat_method_selection/data/selection_scope.csv)
used 12 cases from five paintings later present in the benchmark. Remove
`p001`, `p018`, `p026`, `p039` and `p043` from **every method**. The sensitivity
sample has 295 paintings and 1,180 canonical damaged cases. This removes all
20 canonical cases associated with those paintings.

For each of the eleven N26 measures, take each painting's median across its four
damage types, rank the four methods within that painting in the favourable
direction, give ties their average rank and average the ranks across paintings.
Every method retained its position on all eleven measures. The largest change
in a mean rank was 0.00932 on a 1–4 scale, for crop CLIP similarity.
Kendall's W ranged from 0.694 to 0.818 after exclusion. Ten distinct scalar
quantities underlie these eleven measures. This check addresses sensitivity
to the pilot overlap within this benchmark. It provides no independent test set.

### Stable Diffusion seed choice

Hold the generic prompt, cases and the other three pipelines fixed. Replace
only the primary SD seed with each of 2027, 2028 and 2029 using
[N11's recorded candidates](../outputs/11_stable_diffusion_restoration/data/candidates.csv).
The two groups below overlap. The 60 paintings in the second row also
contribute scratches to the first. For each seed, average the within-painting
medians. Ranges span the four seed-specific means, including seed 2026.

| Same inputs under all four seeds | Masked MAE | Crop SSIM | Crop LPIPS |
|---|---:|---:|---:|
| Thin scratches on 300 paintings | 37.150–37.694 | 0.96298–0.96338 | 0.09355–0.09570 |
| Four damage types on 60 paintings | 25.787–26.275 | 0.93619–0.93663 | 0.09381–0.09590 |

Stable Diffusion placed fourth under each seed on these three reference
measures in both groups. This result cannot be extended to all 2,320 damaged
cases, other metrics, other prompts or visual preferences. Individual
reconstructions can still change considerably across seeds.

### RQ3 and comparable prompt groups

The [N18 inputs](../outputs/18_diffusion_uncertainty_analysis/metrics/uncertainty_calibration_inputs.csv)
contain 480 generic groups and 300 scratch-aware groups. For the generic prompt,
240 paintings contribute one scratch each and 60 contribute all four damage types.
The scratch-aware prompt has one scratch per painting. The published generic
correlations of 0.513 and 0.586 use within-painting medians over this mixed set.

Restrict both prompts to the same 300 scratches. For each painting and prompt,
compare disagreement across four seeds with mean reference error across those
seeds. The brackets give 95% percentile intervals from 2,000 bootstrap samples
of 300 paintings drawn with replacement (NumPy seed 2026). Both prompts use the
same sampled painting indices. Ranks are recalculated within each sample.

| Spearman correlation | Generic, scratches only | Scratch-aware, scratches only |
|---|---:|---:|
| Masked RGB variability and masked MAE | 0.625 [0.546, 0.693] | 0.622 [0.546, 0.686] |
| Pairwise crop LPIPS and reference crop LPIPS | 0.718 [0.645, 0.776] | 0.713 [0.636, 0.772] |

The associations are similar on matched scratches. The larger coefficients in
the original scratch-aware rows cannot by themselves be attributed to prompting.
These intervals describe each association separately. No equivalence test or
calibration of correctness was performed.

## Reading guide

| Topic | Starting points |
|---|---|
| Virtual conservation and real damage | [Van Vijle et al.](https://www.nature.com/articles/s40494-025-01924-3) survey conservation tasks. [Sun et al.](https://www.nature.com/articles/s40494-024-01391-2) discuss ancient paintings and murals. |
| Inpainting | [Telea](https://research.rug.nl/en/publications/an-image-inpainting-technique-based-on-the-fast-marching-method/) for fast marching, [Suvorov et al.](https://openaccess.thecvf.com/content/WACV2022/html/Suvorov_Resolution-Robust_Large_Mask_Inpainting_With_Fourier_Convolutions_WACV_2022_paper.html) for LaMa, [Chen et al.](https://doi.org/10.1109/TMM.2024.3369897) for HINT and [Rombach et al.](https://openaccess.thecvf.com/content/CVPR2022/html/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.html) for latent diffusion. |
| Image quality | [SSIM](https://ece.uwaterloo.ca/~z70wang/research/ssim/), [LPIPS](https://openaccess.thecvf.com/content_cvpr_2018/html/Zhang_The_Unreasonable_Effectiveness_CVPR_2018_paper.html) and the [perception–distortion trade-off](https://openaccess.thecvf.com/content_cvpr_2018/html/Blau_The_Perception-Distortion_Tradeoff_CVPR_2018_paper.html) explain why visual plausibility and reference fidelity can diverge. |
| Complementary evidence | [CLIP](https://proceedings.mlr.press/v139/radford21a.html), [DINOv2](https://arxiv.org/abs/2304.07193) and [CIEDE2000](https://hajim.rochester.edu/ece/sites/gsharma/ciede2000/) motivate feature and colour comparisons. |
| Interpretation | [Angelopoulos et al.](https://proceedings.mlr.press/v162/angelopoulos22a.html) for calibrated uncertainty, [Benjamini and Hochberg](https://rss.onlinelibrary.wiley.com/doi/abs/10.1111/j.2517-6161.1995.tb02031.x) for multiple testing and [Pineau et al.](https://www.jmlr.org/papers/v22/20-303.html) for reproducibility. |

The [annotated bibliography](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/literature_reference_log.md) preserves the full source list, inclusion decisions and limits on interpretation. The [historical model review](https://github.com/Rahul-DS25M008/painting_restoration_eval/blob/5f161f2fb7b2fa08266c321530e68492330e4295/docs/model_audit_notes.md) gives further detail about selection and alternative methods.
