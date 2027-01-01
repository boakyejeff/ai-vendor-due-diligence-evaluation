# ai-vendor-due-diligence-evaluation

Author: Jeffrey Appiagyei (@boakyejeff)

A vendor evaluation scorecard run on synthetic vendor claims, built for a
follow-up to ON Partners in Dec 2026. All three vendors are fictional and
every claim is synthetic. No real firm is assessed. Built for this follow-up,
never past employment work.

## Problem

AI leaders hear vendor pitches where the most polished presentation often
carries the least testable evidence. Without a scorecard, the ranking after
a pitch meeting is a ranking of presentation quality. The leadership skill
is ranking by evidence instead, and knowing which single question does most
of the separating.

## Approach

- Three fictional vendors each make 14 synthetic claims (seed 11) across six
  categories: accuracy, cost saving, speed, risk reduction, integration, and
  roadmap. Vendor A is set up to pitch best and evidence least, Vendor B to
  pitch plainly and evidence most, Vendor C to sit between.
- Every claim gets a pitch-strength score from 1 to 5 and four evidence
  scores from 0 to 3: benchmark design, leakage control, drift monitoring,
  and failure reporting.
- A claim counts as untestable when its total evidence is 3 or less of 12,
  or when it has no benchmark design behind it at all.
- Vendors are ranked by pitch and by evidence, untestable claims are counted
  by category, and each evidence check is removed in turn to see which one
  drives any ranking flip.

The scoring core lives in rubric_engine.py, a shared engine reused across
three follow-up projects so each one scores the same way.

## How to run

    python3 run.py

Uses only the standard library and numpy. It writes results.json and
results.md next to the script. The run is seeded, so the numbers below
reproduce exactly.

## Results from the actual run

- The evidence ranking flips the pitch ranking. Vendor A (fictional) pitches strongest at 4.41 of 5 but scores lowest on evidence at 44.0% across its 14 claims. Vendor B (fictional) pitches plainest at 3.24 of 5 and scores highest on evidence at 62.5% across its 14 claims.
- 9 of 42 claims carry no testable evidence under the stated definition. They concentrate in roadmap claims, 4 of 6 roadmap claims, while speed and integration claims were all testable in this run.
- Benchmark design is the decisive check: it contributes +0.86 of the evidence gap between Vendor B and Vendor A on a 0 to 3 scale, ahead of failure reporting at +0.78. Asking one question, how was that benchmark built and on whose data, separates the field more than any other single check.
- Vendor A also carries the most untestable claims, 5 of its 14 claims, against 1 of 14 for Vendor B and 3 of 14 for Vendor C. Pitch polish and evidence quality point in opposite directions in this synthetic set, which is exactly the trap a due-diligence scorecard exists to catch.

| Vendor (all fictional) | Pitch strength of 5 | Evidence score, % across 14 claims | Untestable claims |
|---|---|---|---|
| Vendor A | 4.41 | 44.0 | 5 of 14 |
| Vendor B | 3.24 | 62.5 | 1 of 14 |
| Vendor C | 3.52 | 56.5 | 3 of 14 |

## Due-diligence checklist for a first vendor meeting

1. Benchmark design: how was the headline number measured, on whose data,
   and can we rerun it on ours before signing?
2. Leakage control: what data could have leaked into training or tuning,
   and how was that ruled out?
3. Drift monitoring: what is watched after launch, how often, and what
   threshold triggers action?
4. Failure reporting: show the failure taxonomy and the worst recent
   failures, not only the average.
5. For every roadmap claim, name the evidence that exists today, separate
   from the promise.

## Limits

- Fictional vendors and synthetic claims. The profiles are set up so pitch
  and evidence diverge; the method, not the ranking, is the deliverable.
- Evidence scores here are assigned by construction. In a real meeting they
  come from documents the vendor must produce, which is the point of the
  checklist.
- 42 claims and one seed. Category counts of 6 to 9 claims each are
  directional.
- Evidence quality is not product quality. A vendor can evidence well and
  still be the wrong fit on price, integration, or support.

## Tie to my record

This build is tied to my real evaluation record, and it is labeled as built for this follow-up, not past employment. At Handshake AI (Oct 2025 to May 2026) I worked on evaluation rubrics, failure taxonomies, and model-drift memos. My llm-rag-evaluator project scored retrieval answers over 200 documents and 396 QA pairs, evaluation only. I am a PhD candidate in Data Science and Informatics at the University of Missouri, and a 2026 World Food Prize Foundation Top Agri-food Pioneer. Portfolio: https://boakyejeff.github.io
