"""ai-vendor-due-diligence-eval

Built for a Batch 14 follow-up to ON Partners (Dec 2026). All three vendors
are fictional and every claim is synthetic. This is an evaluation scorecard,
not a claim of past employment work and not an assessment of any real firm.

Question: when an AI leader sits through vendor pitches, does ranking by
evidence quality change the answer versus ranking by pitch polish, which
claim types arrive with no testable evidence, and which single due-diligence
check drives the difference?

Method: three fictional vendors each make 14 synthetic claims across six
categories (accuracy, cost saving, speed, risk reduction, integration,
roadmap). Every claim gets a pitch-strength score (1 to 5, how convincing it
sounds) and four evidence scores (0 to 3 each: benchmark design, leakage
control, drift monitoring, failure reporting). Vendors are ranked both ways,
untestable claims are counted by category, and each evidence check is
removed in turn to see which one causes any ranking flip.

Run: python3 run.py   (writes results.json and results.md next to this file)
"""
import json
from pathlib import Path

import numpy as np

from rubric_engine import rank_desc, weighted_score

HERE = Path(__file__).resolve().parent
SEED = 11
CLAIMS_PER_VENDOR = 14
CATEGORIES = ["accuracy", "cost_saving", "speed", "risk_reduction",
              "integration", "roadmap"]
EVIDENCE_CHECKS = ["benchmark_design", "leakage_control",
                   "drift_monitoring", "failure_reporting"]
EVIDENCE_WEIGHTS = {name: 25 for name in EVIDENCE_CHECKS}
# A claim counts as untestable when its total evidence is 3 or less out of
# 12, or when it has no benchmark design behind it at all.
UNTESTABLE_TOTAL_MAX = 3

# Fictional vendor profiles. Vendor A pitches best and evidences least,
# Vendor B pitches plainly and evidences most, Vendor C sits between.
VENDORS = {
    "Vendor A (fictional)": {"pitch_mean": 4.4, "pitch_sd": 0.5,
                             "evidence_p": [0.08, 0.28, 0.48, 0.16]},
    "Vendor B (fictional)": {"pitch_mean": 3.1, "pitch_sd": 0.6,
                             "evidence_p": [0.04, 0.16, 0.38, 0.42]},
    "Vendor C (fictional)": {"pitch_mean": 3.8, "pitch_sd": 0.6,
                             "evidence_p": [0.06, 0.30, 0.40, 0.24]},
}
# Roadmap claims are structurally harder to evidence than accuracy claims.
CATEGORY_EVIDENCE_SHIFT = {"accuracy": 0.0, "cost_saving": -0.4, "speed": -0.1,
                           "risk_reduction": -0.5, "integration": -0.2, "roadmap": -0.9}


def make_claims(rng, vendor, profile):
    claims = []
    for i in range(CLAIMS_PER_VENDOR):
        category = CATEGORIES[i % len(CATEGORIES)]
        pitch = float(min(5.0, max(1.0, rng.normal(profile["pitch_mean"], profile["pitch_sd"]))))
        evidence = {}
        for check in EVIDENCE_CHECKS:
            raw = rng.choice([0, 1, 2, 3], p=profile["evidence_p"])
            shifted = int(round(raw + CATEGORY_EVIDENCE_SHIFT[category]))
            evidence[check] = int(min(3, max(0, shifted)))
        total = sum(evidence.values())
        claims.append({
            "vendor": vendor, "claim_id": f"{vendor.split()[1]}-{i + 1:02d}",
            "category": category, "pitch_strength": round(pitch, 2),
            "evidence": evidence, "evidence_total_of_12": total,
            "evidence_score_pct": round(weighted_score(
                {k: v / 3 * 100 for k, v in evidence.items()}, EVIDENCE_WEIGHTS), 1),
            "untestable": bool(total <= UNTESTABLE_TOTAL_MAX or evidence["benchmark_design"] == 0),
        })
    return claims


def vendor_summary(claims, checks=EVIDENCE_CHECKS):
    return {
        "mean_pitch_strength_of_5": round(float(np.mean(
            [c["pitch_strength"] for c in claims])), 2),
        "mean_evidence_score_pct": round(float(np.mean(
            [weighted_score({k: c["evidence"][k] / 3 * 100 for k in checks},
                            {k: 25 for k in checks}) for c in claims])), 1),
        "untestable_claims": int(sum(c["untestable"] for c in claims)),
        "claims_total": len(claims),
        "mean_evidence_by_check_of_3": {
            k: round(float(np.mean([c["evidence"][k] for c in claims])), 2)
            for k in EVIDENCE_CHECKS},
    }


def main():
    rng = np.random.default_rng(SEED)
    all_claims, summaries = [], {}
    for vendor, profile in VENDORS.items():
        claims = make_claims(rng, vendor, profile)
        all_claims.extend(claims)
        summaries[vendor] = vendor_summary(claims)

    names = list(VENDORS)
    pitch_rank = [names[i] for i in rank_desc(
        [summaries[n]["mean_pitch_strength_of_5"] for n in names])]
    evidence_rank = [names[i] for i in rank_desc(
        [summaries[n]["mean_evidence_score_pct"] for n in names])]
    ranking_flipped = pitch_rank[0] != evidence_rank[0]

    # Which single check drives the flip? Measure each check's contribution
    # to the evidence gap between the evidence leader and the pitch leader,
    # and rerun the ranking with each check removed.
    leader, pitch_leader = evidence_rank[0], pitch_rank[0]
    gap_contribution = {
        k: round(summaries[leader]["mean_evidence_by_check_of_3"][k]
                 - summaries[pitch_leader]["mean_evidence_by_check_of_3"][k], 2)
        for k in EVIDENCE_CHECKS}
    ablation = {}
    for dropped in EVIDENCE_CHECKS:
        kept = [k for k in EVIDENCE_CHECKS if k != dropped]
        scores = {}
        for vendor in names:
            vendor_claims = [c for c in all_claims if c["vendor"] == vendor]
            scores[vendor] = vendor_summary(vendor_claims, kept)["mean_evidence_score_pct"]
        ablation[f"without_{dropped}"] = {
            "leader": max(scores, key=scores.get), "scores_pct": scores}
    decisive_check = max(gap_contribution, key=gap_contribution.get)

    untestable_by_category = {}
    for cat in CATEGORIES:
        cat_claims = [c for c in all_claims if c["category"] == cat]
        untestable_by_category[cat] = {
            "untestable": int(sum(c["untestable"] for c in cat_claims)),
            "claims": len(cat_claims),
            "untestable_pct": round(100 * np.mean([c["untestable"] for c in cat_claims]), 1),
        }

    results = {
        "project": "ai-vendor-due-diligence-eval",
        "data": "synthetic claims, fictional vendors, seeded (seed 11), "
                "3 vendors x 14 claims, no real firm assessed",
        "evidence_checks": EVIDENCE_CHECKS,
        "untestable_definition": "total evidence 3 or less of 12, or benchmark_design score 0",
        "vendors": summaries,
        "pitch_ranking": pitch_rank,
        "evidence_ranking": evidence_rank,
        "ranking_flipped": ranking_flipped,
        "gap_contribution_leader_minus_pitch_leader": gap_contribution,
        "decisive_check": decisive_check,
        "ablation": ablation,
        "untestable_by_category": untestable_by_category,
        "total_untestable_claims": int(sum(c["untestable"] for c in all_claims)),
        "total_claims": len(all_claims),
        "claims": all_claims,
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    lines = ["# ai-vendor-due-diligence-eval results", "",
             "Fictional vendors, synthetic claims, seed 11. Built for this follow-up.", "",
             "| Vendor | Pitch strength (of 5) | Evidence score (%) | Untestable claims |",
             "|---|---|---|---|"]
    for name in names:
        s = summaries[name]
        lines.append(f"| {name} | {s['mean_pitch_strength_of_5']} | "
                     f"{s['mean_evidence_score_pct']} | {s['untestable_claims']} of {s['claims_total']} |")
    lines += ["", f"Pitch ranking: {' > '.join(pitch_rank)}",
              f"Evidence ranking: {' > '.join(evidence_rank)}",
              f"Ranking flipped at the top: {ranking_flipped}. "
              f"Decisive check: {decisive_check}.",
              "", "## Untestable claims by category", "",
              "| Category | Untestable | Claims | Untestable (%) |", "|---|---|---|---|"]
    for cat, v in untestable_by_category.items():
        lines.append(f"| {cat} | {v['untestable']} | {v['claims']} | {v['untestable_pct']} |")
    lines += ["", "## Evidence gap by check (evidence leader minus pitch leader, of 3)", ""]
    for k, v in gap_contribution.items():
        lines.append(f"- {k}: {v:+}")
    (HERE / "results.md").write_text("\n".join(lines) + "\n")

    for name in names:
        s = summaries[name]
        print(f"{name}: pitch {s['mean_pitch_strength_of_5']}/5, evidence "
              f"{s['mean_evidence_score_pct']}%, untestable {s['untestable_claims']}/{s['claims_total']}")
    print(f"Pitch ranking: {pitch_rank}")
    print(f"Evidence ranking: {evidence_rank}, flipped={ranking_flipped}, decisive={decisive_check}")
    print(f"Untestable total {results['total_untestable_claims']} of {results['total_claims']} claims")
    print("Wrote results.json and results.md")


if __name__ == "__main__":
    main()
