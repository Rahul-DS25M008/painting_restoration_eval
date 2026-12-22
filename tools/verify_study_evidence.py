"""Cross-check the thesis claims against saved CSVs without running a model.

From the repository root with PYTHONPATH=src, run
python -m tools.verify_study_evidence
This only reads local evidence. Supplementary analyses are descriptive.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import friedmanchisquare, rankdata, spearmanr

from tools.build_reporting_errata import MODELS, saved_anchors, verify_statistics

ROOT = Path(__file__).resolve().parents[1]
SD = "stable_diffusion_inpainting"
SEEDS = [2026, 2027, 2028, 2029]
GENERIC = "p00_generic"
CANONICAL = r"canonical__p\d+__(loss_large|loss_small|mixed_damage|scratch_thin)"


def require(condition, label):
    if not condition:
        raise ValueError(f"Evidence check failed: {label}")


def read(stage, table, columns=None):
    path, = (ROOT / "outputs").glob(f"{stage}_*/{table}.csv")
    return pd.read_csv(path, usecols=columns, low_memory=False)


def populations(sd):
    registry = read("08", "data/case_registry").set_index("case_id", verify_integrity=True)
    eligibility = read("08", "data/model_eligibility").pivot(
        index="case_id", columns="model_id", values="eligible"
    )[MODELS]
    require(len(registry) == 3425 and registry.painting_id.nunique() == 300, "registry")
    require(eligibility.index.sort_values().equals(registry.index.sort_values()), "case keys")
    require(eligibility.notna().all().all() and eligibility.nunique(axis=1).eq(1).all(), "matched eligibility")
    cases = registry.loc[eligibility[SD]]
    require(cases.experiment_id.value_counts().to_dict() == {
        "canonical_missing_region": 1500, "damage_size_sensitivity": 245,
        "mask_robustness": 525, "synthetic_degradation": 350,
    }, "eligible cases by branch")
    primary = sd[sd.execution_role.eq("primary")]
    require(primary.seed.eq(2026).all() and primary.prompt_variant_id.eq(GENERIC).all(), "SD primary")
    tables = [read(n, "data/restorations") for n in ("09", "10", "12a")] + [primary]
    candidates = pd.concat([t[["candidate_id", "case_id", "model_id", "status"]] for t in tables])
    keys = candidates.pivot(index="case_id", columns="model_id", values="candidate_id")
    require(keys[MODELS].reindex(cases.index).notna().all().all() and len(candidates) == 10480
            and candidates.candidate_id.nunique() == 10480 and candidates.status.eq("completed").all(),
            "four complete pipelines")
    xl = read("12", "data/candidates")
    require(xl.status.value_counts().to_dict() == {"completed": 24, "skipped": 10, "timed_out": 1}
            and xl.painting_id.nunique() == 30 and xl[xl.status.eq("completed")].painting_id.nunique() == 19,
            "SDXL feasibility")
    extra = read("22", "data/candidates")
    require(set(extra.case_id) == set(cases.index[cases.experiment_id.eq("damage_size_sensitivity")])
            and extra.status.eq("completed").all() and extra.prompt_variant_id.eq(GENERIC).all()
            and extra.groupby("case_id").seed.apply(sorted).map(lambda s: s == SEEDS[1:]).all(),
            "245 damage-size extensions")
    print("Registry, eligibility, 10,480 primary candidates, SDXL and N22 verified.")
    return candidates, cases


def supplements():
    portraits = read("d02", "data/portrait_screening")
    hands = read("d02", "metrics/hand_region_comparison")
    hands = hands[hands.is_primary_comparison_candidate & hands.model_id.isin(MODELS)]
    require(portraits.painting_id.nunique() == 60 and hands.painting_id.nunique() == 20
            and hands.case_id.nunique() == 45 and hands.groupby("case_id").model_id.nunique().eq(4).all(),
            "D02 hand sample")
    physical = read("d03", "data/case_registry")
    restored = read("d04", "data/candidates")
    primary = restored[restored.candidate_role.eq("primary")]
    require(physical.painting_id.nunique() == 10 and physical.category.nunique() == 5
            and physical.category.value_counts().eq(2).all() and set(physical.case_id) == set(restored.case_id),
            "D03 to D04 handoff")
    require(len(primary) == 40 and set(primary.model_id) == set(MODELS)
            and primary.groupby("case_id").model_id.nunique().eq(4).all()
            and restored.candidate_id.nunique() == len(restored) == 70 and restored.status.eq("completed").all()
            and (~restored.has_clean_reference & ~restored.reference_fidelity_metrics_applicable).all(),
            "physical candidates and reference policy")
    sd = restored[restored.model_id.eq(SD)]
    require(sd.groupby("case_id").seed.apply(sorted).map(lambda s: s == SEEDS).all()
            and sd.groupby("case_id").prompt.nunique().eq(1).all(), "physical SD repeats")
    print("D02 hand coverage, D03/D04 case identities, reference policy and seeds verified.")


def canonical_checks(anchors, cases):
    corrected = pd.read_csv(ROOT / "docs/errata/2026-10-03/corrected_statistical_rows.csv")
    require(corrected.n_cases.eq(1200).all() and corrected.n_paintings.eq(300).all(), "corrected populations")
    verify_statistics(anchors, corrected)
    config = yaml.safe_load((ROOT / "config/evaluation/grouped_statistical_analysis.yaml").read_text("utf8"))
    specs = {a["anchor_id"]: a for a in config["grouped_statistical_analysis"]["quality_anchors"]}
    pilot = read("37", "data/selection_scope")
    omitted = set(pilot.painting_id)
    require(len(omitted) == 5 and pilot.case_id.nunique() == 12, "D01 selection")
    overall = read("21", "metrics/model_comparison", [
        "population_id", "analysis_scope", "anchor_id", "model_id", "restored_mean", "paired_case_count"
    ])
    overall = overall[overall.population_id.eq("core_three_model") & overall.analysis_scope.eq("overall")]
    print("D01 omitted in sensitivity only:", sorted(omitted))
    for name, spec in specs.items():
        group = anchors[anchors.anchor_id.eq(name)]
        raw = group.pivot(index="case_id", columns="model_id", values="value")[MODELS]
        expected = cases.index if name == "structural_affinity_correlation" else cases.index[~cases.index.str.endswith("__zero_control")]
        require(set(raw.index) == set(expected) and np.isfinite(raw.values).all(), name)
        saved = overall[overall.anchor_id.eq(name)].set_index("model_id").loc[MODELS]
        require(saved.paired_case_count.eq(len(raw)).all(), f"paired count {name}")
        np.testing.assert_allclose(raw.mean(), saved.restored_mean, rtol=1e-7, atol=1e-9)
        canonical = raw[raw.index.str.fullmatch(CANONICAL)]
        paintings = canonical.groupby(cases.painting_id).median()
        rows = corrected[corrected.metric_name.eq(spec["metric_name"])
                         & corrected.region_id.eq(spec["region_id"])
                         & corrected.result_kind.eq("paired_model_contrast")]
        require(len(rows) == 6 and paintings.shape == (300, 4), "paired contrasts")
        for r in rows.itertuples():
            sign = 1 if r.comparison_direction == "higher_is_better" else -1
            delta = sign * (paintings[r.model_id] - paintings[r.comparison_model_id])
            np.testing.assert_allclose([delta.median(), delta.mean()], [r.estimate, r.test_statistic],
                                       rtol=1e-7, atol=1e-9)
        reduced = paintings.drop(index=sorted(omitted))
        # Average within-painting ranks with average ranks for tied measurements.
        ascending = rows.comparison_direction.iloc[0] == "lower_is_better"
        before = paintings.rank(axis=1, ascending=ascending).mean().sort_values()
        after = reduced.rank(axis=1, ascending=ascending).mean().sort_values()
        w = friedmanchisquare(*reduced.values.T).statistic / (3 * len(reduced))
        print(name, "same order", before.index.equals(after.index), "leader", after.index[0],
              "max rank shift", round((before - after).abs().max(), 5), "W", round(w, 5))
    print("44 N21 means, 11 Friedman results and 66 paired medians and mean test statistics verified.")



def compare_fixed_cases(primary, sd):
    """Keep the N26 PSNR/SSIM regions and use identical masks for each SD seed."""
    metrics = ["mae", "ssim", "lpips", "psnr", "psnr_crop"]
    values = []
    cols = ["candidate_id", "case_id", "model_id", "metric_name", "region_id", "restored_value", "status"]
    for stage, name in (("13", "classical"), ("14", "lpips")):
        scores = read(stage, f"metrics/{name}_metrics", cols)
        crop = scores.metric_name.eq("psnr") & scores.region_id.eq("mask_bbox_crop")
        scores.loc[crop, "metric_name"] = "psnr_crop"
        regions = dict(mae="masked_region", ssim="mask_bbox_crop",
                       lpips="mask_bbox_crop", psnr="content_region", psnr_crop="mask_bbox_crop")
        keep = (scores.case_id.str.fullmatch(CANONICAL) & scores.status.isin(["ok", "passed"])
                & scores.metric_name.map(regions).eq(scores.region_id))
        values.append(scores[keep])
    ids = ["case_id", "model_id", "candidate_id"]
    scores = pd.concat(values).pivot(index=ids, columns="metric_name", values="restored_value")
    base = primary[primary.case_id.str.fullmatch(CANONICAL)].set_index(ids)
    data = scores.loc[base.index, metrics].reset_index("candidate_id", drop=True)
    require(len(data) == 4800 and np.isfinite(data.values).all(), "canonical metrics")
    matrix = data.unstack("model_id")
    rho = read("26", "metrics/metric_correlations")
    rho = rho[rho.analysis_family_id.eq("psnr_vs_ssim")].set_index("model_id")
    medians = matrix.groupby(matrix.index.str.split("__").str[1]).median()
    for model in MODELS:
        estimate = spearmanr(medians.psnr[model], medians.ssim[model]).statistic
        np.testing.assert_allclose(estimate, rho.loc[model, "correlation"], atol=1e-10)
    # Count unique best scores only. Record ties separately instead of breaking
    # them by model name or implementation order.
    for region in ("psnr", "psnr_crop"):
        utility = [matrix[region], matrix.ssim, -matrix.lpips]
        unique = [x.eq(x.max(axis=1), axis=0).sum(axis=1).eq(1) for x in utility]
        same = unique[0] & unique[1] & matrix[region].idxmax(axis=1).eq(matrix.ssim.idxmax(axis=1))
        changed = same & unique[2] & matrix.lpips.idxmin(axis=1).ne(matrix.ssim.idxmax(axis=1))
        print(region, "H1, 1200 cases: unique PSNR/SSIM agreement", same.sum(), "LPIPS differs", changed.sum(),
              "LPIPS ties within agreement", (same & ~unique[2]).sum(),
              "classical ties", (~(unique[0] & unique[1])).sum())
        print(pd.DataFrame({"agreement": same, "different_lpips": changed})
              .groupby(matrix.index.str.split("__").str[-1]).sum())

    generic = sd[sd.prompt_variant_id.eq(GENERIC) & sd.case_id.str.fullmatch(CANONICAL)]
    repeated = generic[generic.case_id.isin(generic.loc[generic.seed.ne(2026), "case_id"])]
    require(repeated.status.eq("completed").all() and repeated.case_id.nunique() == 480
            and repeated.groupby("case_id").seed.apply(sorted).map(lambda s: s == SEEDS).all()
            and repeated.groupby("case_id").prompt.nunique().eq(1).all(), "fixed generic SD groups")
    repeats = repeated.set_index(ids)[["painting_id", "seed"]].join(scores[metrics], validate="1:1")
    require(np.isfinite(repeats[metrics].values).all(), "repeat metrics")
    repeats = repeats.reset_index().set_index(["case_id", "seed"])
    ids_by_case = repeats.painting_id.unstack()[2026]
    complete = ids_by_case.value_counts()
    subsets = {"scratches": ids_by_case.index.str.endswith("__scratch_thin"),
               "all four damage types": ids_by_case.isin(complete.index[complete.eq(4)])}
    for label, selection in subsets.items():
        paintings = ids_by_case[selection]
        require((len(paintings), paintings.nunique()) == ((300, 300) if label == "scratches" else (240, 60)), label)
        for metric in ("mae", "ssim", "lpips"):
            fixed = matrix[metric].loc[paintings.index].groupby(paintings).median()
            variants = repeats[metric].unstack().loc[paintings.index, SEEDS].groupby(paintings).median()
            np.testing.assert_allclose(fixed[SD], variants[2026])
            ranks = [fixed.assign(**{SD: variants[s]}).mean().rank(ascending=metric != "ssim") for s in SEEDS]
            print(label, metric, "means", fixed.mean().round(6).to_dict(), "SD", variants.mean().round(6).tolist(),
                  "SD ranks", [float(r[SD]) for r in ranks])


def uncertainty():
    source = read("18", "metrics/uncertainty_calibration_inputs")
    saved = read("26", "metrics/statistical_results")
    saved = saved[saved.result_kind.eq("uncertainty_performance_association")].set_index(
        ["scope_value", "analysis_family_id"]
    ).sort_index()
    pairs = [("rgb_std_mean_masked", "reference_mae_masked_mean"),
             ("lpips_pair_mean_crop", "reference_lpips_crop_mean")]
    require(len(source) == source.uncertainty_group_id.nunique() == 780
            and source.seed_count.eq(4).all(), "canonical seed groups")
    # Same resampled painting indices for both prompts, including ties in ranks.
    samples = np.random.default_rng(2026).integers(0, 300, size=(2000, 300))
    expected_ids = None
    for prompt in (GENERIC, "p05_scratch_aware"):
        arm = source[source.prompt_variant_id.eq(prompt)]
        scratches = arm[arm.case_label.eq("scratch_thin")].set_index("painting_id", verify_integrity=True).sort_index()
        require(len(scratches) == 300 and (expected_ids is None or scratches.index.equals(expected_ids)),
                "same scratch paintings")
        expected_ids = scratches.index
        for x, y in pairs:
            original = arm.groupby("painting_id")[[x, y]].median()
            rho = spearmanr(original[x], original[y]).statistic
            np.testing.assert_allclose(rho, saved.loc[(prompt, x + "__" + y), "estimate"], atol=1e-10)
            def centred_ranks(column):
                ranks = rankdata(scratches[column].to_numpy()[samples], axis=1)
                return ranks - ranks.mean(axis=1, keepdims=True)
            a, b = centred_ranks(x), centred_ranks(y)
            estimates = (a*b).sum(axis=1) / np.sqrt((a*a).sum(axis=1) * (b*b).sum(axis=1))
            require(np.isfinite(estimates).all(), "bootstrap correlation")
            print(prompt, x, "original", round(rho, 4), "scratch", round(spearmanr(scratches[x], scratches[y]).statistic, 4),
                  "95% percentile interval", np.quantile(estimates, [.025, .975]).round(4))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so the original statistical checks remain active.")
    sd = read("11", "data/candidates")
    primary, cases = populations(sd)
    supplements()
    compare_fixed_cases(primary, sd)
    uncertainty()
    canonical_checks(saved_anchors(ROOT, {}), cases)


if __name__ == "__main__":
    main()
