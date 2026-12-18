# Metrics

Two numbers are enough to tell whether the workflow helps. Collect them by hand
from `docs/sdlc/` and your git history; no tooling is required.

## Speed: intent -> merge cycle time

Days from the date in the artifact folder name (`docs/sdlc/<yyyy-mm-dd>-<slug>/`,
the day the intent was written) to the merge of the resulting change. Report the
median per tier (routine and critical separately) per month. A rising median
means the process, not the code, is the bottleneck: look at how long plans wait
for approval and how often the verifier returns a change.

## Quality: verifier return rate

Share of verified changes whose first verifier round ended in "Return to
implementer" (count them from the `Round 1` verdicts in `verification.md`). Read
it together with **defects escaping to review**: findings the reviewer raised that
the verifier had accepted. A high return rate with few escapes means the verifier
is doing its job; a low return rate with many escapes means it is too lenient (or
the tier was too low), so tighten the plan's verification commands.

Review these once a month with the team and change `REVIEW.md` accordingly.
