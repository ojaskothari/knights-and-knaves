# Handoff: Knights & Knaves RLAIF

Written 2026-12-28 so a new chat can continue. Read this first, then the last three entries of `LOG.md`. `INFO.md` and `notebook.ipynb` still describe the old plan.

## New direction, 2026-12-29 (overrides the explanation plan below)

Ojas's idea: use RLAIF on the **lesson-trained Qwen** (`~/Downloads/final`) for 4-person puzzles. It got 21 of 40 right because it stops after 8 of the 16 cases and then makes up an answer; its logic is fine. The explanation task is paused, since 50 examples made it worse.

- **Latest (2026-12-30):** the 5-step Colab trial worked ($0.077, 18 minutes). The judge prompt was then fixed to score how many of the 16 cases are covered. Qwen's attempts are too alike to learn from quickly, but the temperature test on Kaggle (`kaggle.ipynb`) showed enough useful variety to try. Ojas approved up to $1.50 for the full run: `kaggle_rlaif.ipynb`, part 1 (25 steps, $0.55 limit), then a check, then part 2 only if it looks good. See the end of `LOG.md`.
- Done: Claude judges these answers well without the key (`results/judge_4_people/`), the judge prompt is fixed, and 400 new puzzles are in `data/train_4.jsonl`.
- Done 2026-12-30: the "before" score is 123 of 200 (61.5% ±6.8), in `results/test_4_before.jsonl`. Right on 90 of 97 when the real answer is in the first 8 cases, 33 of 103 when it is in the last 8.
- Built 2026-12-30: the GRPO trial (`train.py --puzzles`, notebook section 10). Next: Ojas runs it on Colab. 5 steps, about $0.09 expected, $0.20 limit. The full run (rough estimate $1.30 for 75 steps) is not approved yet; set its cost from the trial.
- Fair comparison: also train a version on a few 4-person lessons, which may fix the habit more cheaply.

## Goal

Show the effect of RLAIF on a small model (Qwen2.5-3B-Instruct) using Knights & Knaves puzzles, then make a conceptual video about it.

**Current task:** Qwen reads a puzzle and its full code-written solution, then explains in 2-3 human-sounding sentences why the answer is right. An answer key can teach solving, but it can't say which explanation is clearest. That is the job for AI feedback.

## Where things stand

Step 1 (the check before any training) is finished except for the user's own judging. The scoring looks usable, but Qwen's explanations are mostly bad, so **RLAIF should not start yet**.

**Waiting on the user:**
1. Their picks for the 30 blind pairs in `results/explanations/judge_these.md` (format `1A 2B 3T`, T = tie).

All 50 example explanations are written and within 75 words.

Do not reveal `results/explanations/key_open_after_judging.json` or Claude's scores for those pairs until the picks are in.

## What was done

| Stage | Result |
|---|---|
| Puzzles, checker, Claude judge | Built. The judge agreed with the answer key on 827 of 840 answers |
| Original Qwen, official test | 48.0 / 25.5 / 17.5% right for 2 / 3 / 4 people |
| Lessons (supervised, 1,500 code-written solutions) | Practice test: 2p 44→100%, 3p 36→98%, 4p 20→52.5%. Official "after" test never run |
| First RLAIF run (DPO, 188 pairs, logic scores) | Failed: practice accuracy 30.4→26.6% (within noise), good-logic answers 5→4. Both winners and losers became less likely |
| Step 1 of the explanation plan | Below |

The 98% may be partly familiar logic: 135 three-person logic patterns in dev/test also appear in training.

### Step 1 results

50 training puzzles (40 three-person, 10 two-person), 4 explanations each at temperature 0.9. Claude Haiku 5.5 scored each group of 4 from 1 to 10, twice, with the order reversed.

- Average score 3.7. Only 7 of 50 puzzles had an explanation averaging 7+.
- 98 of 200 explanations had a false step according to both gradings (121 according to at least one).
- 44 of 50 puzzles had a best-worst gap of 2+ points.
- Repeat scores differed by about 1 point (correlation 0.69). No clear position bias.
- The lesson-trained Qwen scored 3.2 against 4.0 for the original on the same 10 puzzles, so use the **original**.
- Claude misses mistakes. It gave 8.5 to an explanation saying all three people tell the truth, though one is a knave. The grading prompt needs to be stricter.

## What the recent discussion was about

- **DPO or Google's way?** The user was worried that DPO only widens the gap between two answers. That is a real weakness and matches the failed run, so the plan moved to live practice with scores.
- **Scorer or Claude directly?** The user suggested using Claude directly. Google tested this in the same study (arXiv 2309.00267): AI scores during training won 74% (65% at equal length) against 68% (59%) with a separate scorer and the same small judge. We chose Claude directly.
- **2 or 4 explanations?** Google's pairs were for training a scorer. Its direct version scored summaries one at a time. We proposed 4 so their average can be the baseline (GRPO), and to make grading cheaper.
- **Human examples first?** Google's summary model had this warm-up. Its chat experiment started from an instruction-tuned model without one and still won 66%. After step 1, the recommendation became yes.

## What's left

1. Get the user's 30 picks and compare them with the key. Target: at least 70% agreement, not counting ties, and most pairs not ties.
2. **Done 2026-12-28:** stricter grading prompt (`scripts/grade_strict.py`, scores in `step1_scores_strict.jsonl`). It caught 85 of 92 labelled false steps against 81 before, and repeats agree more (0.78 against 0.69). One grading can still miss an error. Only 1 of 50 puzzles now has an explanation averaging 7+. See the last `LOG.md` entry. Who made `false_step_labels.json` is not recorded.
3. **Run 2026-12-28, and it made the logic worse:** false steps found both times went from 122 to 179 of 200, and the average score from 2.6 to 1.9 (`explain_before*.jsonl`, `explain_after*.jsonl`). Do not start RLAIF from this model. The next step is undecided; see the last `LOG.md` entry. How it was run: `explain.py` and notebook section 8 (needs a push first, because Colab clones the repo). Grade with `scripts/grade_strict.py all <file>`. Background: **written, not trained on yet:** 50 example explanations, written by the user with help from an AI that isn't Claude (never call them human-written). 10 are in `results/examples/write_these.md` and 40 in `write_these_2.md`; Claude checked the logic of all of them. Limit: 75 words, no sentence limit, and Qwen's prompt must be changed to match. Then train Qwen on them and rerun the step 1 check. Fifty may fix the style but not the false logic. If scores don't clearly rise, rethink the task before spending credit.
4. The overlap filter is rebuilt (`logic()` in `results/examples/pick.py`; it doesn't filter two-person puzzles). Use it to choose about 1,000 training puzzles.
5. Tiny Colab trial of GRPO with Claude scoring, to measure speed, memory and real API cost. Nothing for this is written yet.
6. Main training: about 1,000 puzzles, 4 explanations each, two passes (8,000 explanations). Compare with the pre-RLAIF model along the way and stop if it isn't winning.
7. Final test on 400 new puzzles, judged by a different Claude model plus blind votes from friends. Success: at least 58% wins at similar length with no more mistakes. **The "before" model is Qwen after the examples but before RLAIF**, so the examples don't get the credit.
8. Update `INFO.md`, the notebook, the README and the video script. Make the video.

**Known risks:** far less practice than Google (8,000 explanations against roughly a million), false logic in about half the explanations, a judge that misses errors, and Qwen learning to sound right. The estimate of a 60% chance of a clear win was a guess made before step 1; the results make it less likely without a fix.

## User's preferences and limits

- Don't use API credit if it isn't needed. About $4.40 of $5 is left. Only the run in `kaggle_rlaif.ipynb` is approved ($1.50 limit); for anything else, state the purpose and maximum cost first. The key is only in `.env` (git-ignored) and Colab Secrets. Never print or commit it.
- 8,000 grades would cost very roughly $5 one at a time, or $1.50-2 in groups of 4 (unmeasured).
- Grading from the Mac runs on the user's Claude plan with the `claude` command and costs no credit. Colab would need the API key.
- Keep replies short, simple and concrete, with examples. Think critically instead of just agreeing, and find problems before starting.
- Stay close to the Google study. Knights & Knaves must stay in the story.
- Rejected: Reddit posts, hint-giving, the coin-flip comparison, code-written explanations, and RLAIF where an answer key already works.
- Update `LOG.md` after each step; it feeds the video (🎬 marks good moments).
- Commit as `ojaskothari`, with no co-author line. The GitHub repo is public. Ask before committing or pushing.

## Technical notes

- **Files:** explanations, scores, blind pairs and the scripts that made them are in `results/explanations/`. The scripts have temporary paths written into them, so fix those before reusing them.
- **Overlap filter bug:** `write.py` compares puzzles with `structure()` from `puzzles.py`, and it removed 0 of 1,500 puzzles. An earlier, separate check found overlap and left 1,056 usable (300 two-person, 756 three-person). Rebuild that check before training. Step 1 trained nothing, so its results are unaffected.
- **The Mac (16 GB)** can run Qwen but not train it. Writing 200 explanations was slow because memory ran out. Close Chrome and run one model at a time.
- **Python setup** lives in a temporary folder and has been wiped once. Rebuild with `torch==2.14.1 transformers==5.20.2 peft==0.21.3 accelerate`. The Qwen download is there too and may need downloading again (about 6 GB; about 12 GB of disk is free).
- **Training** runs on Colab's T4. `prefer.py` is the old DPO trainer.
- **User's downloads, don't delete:** `~/Downloads/final` (lesson-trained Qwen) and `~/Downloads/final 2` (first RLAIF run).

## Git

Everything is pushed except `islands.py` and `tests/test_islands.py`, which are from an abandoned idea and are left out on purpose.
