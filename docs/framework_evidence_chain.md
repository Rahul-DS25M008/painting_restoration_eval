# What the additional evidence changes

[Supplementary checks](#supplementary-checks-on-saved-measurements) cover the PSNR and SSIM baseline, HINT selection, SD seed choice and matched prompt comparisons.

These examples use saved Controlled-300 measurements, not new restorations or
retrospective expert labels. The full candidate identifiers, all four methods'
values and exact metric-row identifiers are in the
[machine-readable evidence](errata/2026-10-03/framework_examples.json).

## 1. Aggregate conclusion changes: a tie becomes separable

In N28, `only_classical` retains two anchors: masked MAE and crop SSIM. LaMa
wins MAE and Telea wins SSIM, producing `lama|opencv_telea` under the saved
family-balanced comparison policy. `complete_approved_framework` retains eleven
anchors across ten families and produces `lama`. This is an aggregate comparison,
so no single case or candidate ID applies.

The exact N28 source rows are `ablation_1ac0cd489f68a3d6d826` (classical only)
and `ablation_07676bcaa7871b5746bc` (complete framework), in
[`ablation_results.csv`](../outputs/28_metric_and_region_policy_ablation/metrics/ablation_results.csv).
Their 2,620-case count describes coverage: ten constituent anchors use 2,320
nonzero cases, while structural affinity includes 300 identity controls. The
policy outcome is not a universal quality score or independent evidence that
the richer policy is always correct. MAE and mean spatial error are equivalent
scalars; family labels do not make them independent measurements.

## 2. A high structural score hides a relative perceptual disadvantage

Case: `canonical__p009__loss_small`. Candidate:
`candidate__opencv_telea__canonical__p009__loss_small__c00`.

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

Selection rule: among the 1,200 canonical nonzero cases, retain candidates with
SSIM ≥ 0.9, SSIM rank 1 and LPIPS rank 4 within the four primary methods. Select
the first case ID/candidate ID in lexicographic order. There were 82 qualifying
candidates. The threshold is an illustrative selection rule, not a validated
quality-acceptance threshold. Stable Diffusion uses its preselected generic
prompt, seed 2026; no best-seed search was used.

## 3. Counterexample: richer evidence leaves the conclusion unchanged

Case: `canonical__p002__loss_large`. Candidate:
`candidate__lama__canonical__p002__loss_large__c00`.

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

Selection rule: first canonical nonzero case ID/candidate ID in lexicographic
order with both SSIM rank 1 and LPIPS rank 1 (416 qualifying candidates).
Ranks use the minimum rank for ties. Neither example estimates how frequently
a trained conservator would change a decision.

## Traceability

The case examples use the same saved measurement sources underlying N21:
N13 `classical_metrics.csv` (SSIM and MAE), N14 `lpips_metrics.csv`, and N17
`local_consistency.csv` (CIEDE2000). The linked JSON lists each exact source
path and row ID for all sixteen measurements per example. Input SHA-256 hashes
and the deterministic selection implementation are recorded in the
[errata verification receipt](errata/2026-10-03/verification.json) and
[`build_reporting_errata.py`](../tools/build_reporting_errata.py).

## Supplementary checks on saved measurements

These are post hoc checks on the recorded outputs. They preserve the original
hypotheses, candidate selections, primary tables and [reporting corrections](errata/2026-10-03/README.md).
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
