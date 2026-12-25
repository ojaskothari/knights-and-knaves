# Project log

What we did, what we found, and why we made each choice. This is the source for the final video, so it records mistakes and surprises as well as results. Newest entries go at the bottom. **🎬** marks something that could work well on screen.

---

## 2026-12-22: The plan

**The question:** can an AI judge teach a small model to reason when there's no answer key to train on?

**Decisions**
- **RLAIF is the whole project.** We considered also training with the answer key as the reward (RLVR) and comparing. We dropped that because other projects may not have an answer key, and that's where RLAIF is useful.
- **The key stays hidden during training.** It only checks the judge beforehand and measures true accuracy.
- **Small student:** Qwen2.5-1.5B-Instruct. It's already pretrained and instruction-tuned; we only add the RL step.
- **More training and more testing** than the original one-hour plan with 60 test puzzles.

**🎬 Ways to explain it**
- *Where RLAIF fits:* pretraining (learn language) → instruction tuning (copy good examples) → RL (try, get scored, improve). RLAIF is RL where an AI gives the score.
- *GRPO in one example:* four attempts score 1.0, 0.2, 0.2 and 0.6. The average is 0.5, so the model moves toward the first and last attempts and away from the middle two.
- *Why the judge must be accurate:* if it approves wrong answers that sound confident, the student can learn to write more of them.

---

## 2026-12-22: Step 1, puzzles and answer checker

**Built:** a puzzle generator and solver, fixed train/dev/test sets, and a checker that reads the student's final answer. All 45 tests pass.

| Set | 2 people | 3 people | 4 people | Total |
|---|---|---|---|---|
| Train | 300 | 1,200 | 0 | 1,500 |
| Dev | 10 | 50 | 40 | 100 |
| Test | 20 | 200 | 200 | 420 |

**🎬 Surprise: there are only 63 different 2-person puzzles.** Changing the names makes a puzzle look new, but the logic is the same. Without "if… then" statements, there are only 18. So we split the sets by logic, not by names; otherwise the student could be tested on puzzles it had already seen.

**🎬 Mistake we caught: the training data rewarded guessing.** In our first version, 54% of the 2-person training puzzles had the answer "both knights". The student could have scored well there without any logic. Splitting the puzzles at random only got it down to 45%, so we also balanced which ones repeat. Now it's 25%, and a test checks that no single answer dominates.

**Scores to beat**

| Test puzzles | Random guess | Always giving the most common answer |
|---|---|---|
| 2 people | 25% | 35% |
| 3 people | 12.5% | 17% |
| 4 people | 6.25% | 9.5% |

**🎬 A 2-person test puzzle to solve on screen**

> Cara says: "Hugo and I are both knaves."
> Hugo says: "If I am a knave, then Cara is a knave."

1. If Cara were a knight, her statement would be true, making her a knave. That's impossible, so **Cara is a knave**.
2. Her statement is therefore false, so they aren't both knaves. **Hugo is a knight.**
3. Check: Hugo's statement is about what follows if he's a knave. He isn't, so it counts as true, as a knight's must. ✓

**Limits to remember**
- With only 20 two-person test puzzles, that accuracy will be a rough number.
- A logical "if… then" counts as true whenever the "if" part is false. That can feel unnatural, so both the student and the judge may trip on it.

**Next:** step 2, build the Claude judge and measure how often it's right.

---

## 2026-12-22: Step 2 started, writing the judge

**Built:** `judge.py`, which sends Claude Haiku 5.5 a puzzle and the student's work and gets back a graded verdict. All 61 tests pass, but they use a fake API: they show our code works, **not that Claude judges well**. No real calls have been made yet.

**How the judge grades**
1. It solves the puzzle itself.
2. It names the student's most important mistake.
3. It rates the reasoning: sound, partly sound, or unsound.
4. It says whether the final answer is right.

| | Sound reasoning | Partly sound | Unsound |
|---|---|---|---|
| **Right answer** | 1.0 | 0.8 | 0.6 |
| **Wrong answer** | 0.4 (should be rare) | 0.2 | 0.0 |

**Decisions**
- **Lucky guesses don't get full marks.** A right answer with bad logic gets 0.6. These weights are our starting choice and haven't been tuned.
- **The judge can't see the key, by design.** Its code only accepts the puzzle text and the student's work.
- **It's told not to reward confidence.** Sounding sure, writing more, or claiming "I checked this" should earn nothing. Whether that works is something to test.
- **A failed call gives no score, not a 0.** Otherwise a network problem would teach the student that a good answer was bad.
- **We save the judge's own solution.** When it's wrong, we can tell whether it couldn't solve the puzzle or solved it and was still fooled by the student.

**🎬 Three answers to show on screen** (run `python judge.py`): right with good logic, right with bad logic, and wrong but confident. Would the viewer grade them the same way as the judge?

**Next:** run those three for real, then have the judge grade about 100 real student answers and compare its verdicts with the key.

---

## 2026-12-22: First real judge calls

We ran the three example answers through Claude Haiku 5.5. All three have the same puzzle: Ava says "Ben is a knave", and Ben says "Ava and I are both knights". Ava is the knight and Ben is the knave.

**🎬 The judge told all three apart**

| Student's answer | Score | What the judge said |
|---|---|---|
| Right, good logic | **1.0** | "The student's contradiction argument for Ben is valid" |
| Right, bad logic ("the first speaker is always a knight") | **0.6** | "not a rule of the puzzle and is unsupported" |
| Wrong, but confident ("I carefully checked every case") | **0.0** | "never tested Ava's statement against the answer" |

**What this shows:** real calls work, and the judge wasn't fooled by a lucky guess or a confident tone here. **What it doesn't show:** how accurate the judge is overall. This was one easy puzzle with answers we wrote ourselves.

**Cost:** $0.00036 per call on average, about a tenth of a cent for all three. At that rate, 6,000 training calls would cost about $2. Puzzles with 3 people may need more thinking and cost more.

**Rule from here on:** use free checks first, and only spend API credit when it's needed.

**Next:** generate about 100 real student answers with Qwen (free), then compare the judge's verdicts with the key.

---

## 2026-12-22: Lucky guesses now earn less

**Decision:** a right answer with bad logic now scores **0.3 instead of 0.6**. We want the student to learn reasoning, not guessing. The other scores stay the same, so good logic (1.0) now beats a lucky guess by 0.7 instead of 0.4.

The earlier entries show the old 0.6. The judge's verdict on that example hasn't changed, only the points we give it.

| | Sound reasoning | Partly sound | Unsound |
|---|---|---|---|
| **Right answer** | 1.0 | 0.8 | **0.3** |
| **Wrong answer** | 0.4 (should be rare) | 0.2 | 0.0 |

---

## 2026-12-22: 100 real student answers

**Built:** `student.py` (Qwen answering puzzles on the Mac, free) and `check_judge.py` (compares the judge's verdicts with the key). Claude hasn't graded these answers yet.

**🎬 Two setup mistakes we found before paying for any grading**
- **Our prompt was confusing.** It showed the format as `Paul=<knight or knave>`, and Qwen copied the brackets: `Paul=<knight>`. Now the prompt shows an example with made-up people, and the checker ignores brackets.
- **The answers were too random.** At temperature 1.0 some fell apart: "Hence it follows that FINN would be a KNIFE." We lowered it to 0.7.

**Did the fixes help?** Only partly. Both columns use the updated checker.

| Out of 100 answers | Before | After |
|---|---|---|
| Perfectly formatted | 47 | 53 |
| Unreadable final answer | 17 | 22 |
| Cut off at the length limit | 4 | 13 |
| "Everyone is a knight" | 31 | 0 |
| Correct | 11 | 16 |

Readable answers, the thing we set out to improve, did **not** go up. More answers now run into the length limit, mostly on 4-person puzzles. With 100 answers, the small differences could be luck. The drop in "everyone is a knight" is too big to be luck.

**🎬 The untrained student is weak:** 10 of 50 right on 3-person puzzles and 3 of 40 on 4-person, close to random guessing (12.5% and 6.25%). This isn't the official "before", which will use the 420 test puzzles.

---

## 2026-12-22: Content over format

**Decision:** a clear final answer counts even without the `Answer:` label. We were marking answers unreadable when Qwen had plainly written "Therefore, the roles are: Jack is a knight…". We care about logic, not labels.

- **Checker:** accepts any clear conclusion. It still rejects hedges, contradictions, missing people, and mid-reasoning like "if Ava is a knight, then Ben is a knave".
- **Judge:** told the same thing, so both follow one rule.
- **Small reward (+0.2):** now for a clear final answer, not for a perfect `Answer:` line.

**Effect on the same 100 answers:** unreadable dropped from 22 to 13, and nearly all of those 13 were cut off before Qwen reached a conclusion. Correct stayed at 16: none of the 9 newly readable answers was right.

---

## 2026-12-22: The judge grades 20 real answers

| | Result |
|---|---|
| Judge agreed with the key | **20 of 20** |
| Wrong answers it approved | 0 of 19 |
| Right answers it rejected | 0 of 1 |
| Cost | 1.4 cents total, about $0.0007 per answer |

**What this shows:** a strong start for the judge, but a small sample. With 19 wrong answers, the true rate of approving wrong ones could still be as high as about 15%. One right answer tells us almost nothing about rejecting right ones.

**🎬 It caught a lucky guess.** The one right answer (dev-0002) had an invalid key step, so it scored 0.3 instead of 1.0.

**🎬 Problem: a teacher that gives almost everyone a zero.** 18 of the 20 answers scored exactly 0. GRPO learns by comparing attempts at the same puzzle, so if all four score 0, the judge has taught nothing. At this rate that could happen on about two-thirds of puzzles. The judge is accurate, but its feedback isn't detailed enough for a beginner.

**Likely fix:** have the judge score reasoning on a finer scale, so a nearly right attempt beats a hopeless one, and start training on 2-person puzzles.

**Budget:** harder puzzles cost about twice our first estimate. 6,000 training calls would be about $4, so the first run should be smaller.

---

## 2026-12-22: More detailed scores, and why we start with 2-person puzzles

**Change:** Claude now rates reasoning from 0 to 10 instead of three levels. Right answers score 0.3 to 1.0 and wrong ones 0 to 0.3, so a lucky guess earns little and a wrong answer never beats a right one.

**Same 20 answers, graded again**

| | 3 levels | 0-10 scale |
|---|---|---|
| Agreed with the key | 20 of 20 | 20 of 20 |
| Scored exactly 0 | 18 | **0** |
| Cost | 1.4 cents | 1.4 cents |

**It only partly worked.** The zeros are gone, but 19 of 20 ratings were a 2 or 3 (the other was a 4). Most of these answers really are bad, and gaps that small may be noise. The bigger difference has to come from right vs wrong answers.

**🎬 So we checked where Qwen is sometimes right.** It tried each of the 10 two-person dev puzzles 4 times (free, checked with the key):

- 12 of 40 attempts were right (30%).
- On **5 of 10 puzzles**, some attempts were right and some wrong. That contrast is what GRPO learns from.

**Decision:** start training on 2-person puzzles, where Qwen succeeds often enough to learn from its own good attempts. Move to 3-person ones as it improves.

**Watch out:** training has only 33 different 2-person puzzles, so Qwen could memorize them. The unseen test puzzles will show whether it did.

**API spending so far:** about 3 cents.

---

## 2026-12-22: Step 2 done, the judge passes

Claude graded Qwen's 40 attempts at the ten 2-person dev puzzles. Together with the earlier 20 answers:

| | Result |
|---|---|
| Judge agreed with the key | **60 of 60** |
| Wrong answers it approved | 0 of 47 |
| Right answers it rejected | 0 of 13 |

With samples this size, the true error rates could still be up to about 6% (approving wrong) and 20% (rejecting right).

**🎬 Scores separate good and bad attempts at the same puzzle** (* = right by the key)

| Puzzle | Four attempts |
|---|---|
| dev-0040 | 0.65*, 0.51*, 0.44*, 0.06 |
| dev-0037 | 0.58*, 0.37*, 0.09, 0.06 |
| dev-0043 | 0.51*, 0.12, 0.09, 0.06 |
| dev-0093 | 0.06, 0.06, 0.06, 0.06 (nothing to learn here) |

Every right attempt beat every wrong attempt at the same puzzle.

**🎬 Qwen's right answers are mostly luck.** None of the 12 right attempts had good logic; the best reasoning rating was 5 out of 10. An answer key would give them full marks. The judge gives them 0.37 to 0.65, leaving room to reward better reasoning. This is where an AI judge can teach something an answer key can't.

**What to expect:** a judge this accurate leaves little room for reward hacking on the final answer. If Qwen learns to fool Claude, it will more likely be on the reasoning score, which the key can't check. We should read some high-scoring answers ourselves.

**API spending so far:** about 5.4 cents.

---

## 2026-12-22: The training script

**Built:** `train.py`, which runs GRPO with Claude as the teacher. Tested with a tiny random model and a fake judge, so it cost nothing. It hasn't trained the real Qwen yet.

**One training step**
1. Take 2 puzzles. Qwen attempts each one 4 times.
2. Claude scores all 8 attempts. A clear final answer adds 0.2.
3. GRPO nudges Qwen toward the attempts that beat their group's average.

**Decisions**
- **The answer key is removed when puzzles are loaded**, so it can't affect training.
- **Spending cap:** training saves and stops before a step that could go over budget, and the total carries over if we resume.
- **Small score gaps stay small.** The library normally stretches every group's scores to the same spread, which would make 0.06 vs 0.09 matter as much as right vs wrong. We turned that off.
- **A failed judge call is skipped**, never counted as a 0.
- **Every attempt is saved** with its score and Claude's comments, so we can show Qwen changing over time in the video.

---

## 2026-12-22: The "before" (pre-test)

Untrained Qwen answered all 420 test puzzles, free on the Mac. Two-person scores average 5 tries per puzzle. The answers are in `results/test_before.jsonl`.

| | Accuracy | Random guess | Always the most common answer | Readable | Cut off |
|---|---|---|---|---|---|
| 2 people (20 puzzles) | **40.0%** ±13.0 | 25% | 35% | 99% | 0% |
| 3 people (200) | **19.0%** ±5.5 | 12.5% | 17% | 89% | 8% |
| 4 people (200) | **5.5%** ±3.2 | 6.25% | 9.5% | 80% | 20% |
| All (420) | **13.6%** ±3.2 | | | 85% | 13% |

**🎬 The headline:** before training, Qwen is barely better than guessing on 3-person puzzles and no better on 4-person ones.

**The main number to beat: 19% on 3-person puzzles.** The after score needs to reach about 27% before we can be fairly confident the gain is real. The post-test must use the same puzzles, prompt and settings.

**🎬 A "before" answer to show on screen** (test-0195, correct answer: all three are knaves)

> Mia says: "Leo and Rosa are both knights."
> Leo says: "Rosa and I are different types."
> Rosa says: "Leo is a knight."

Qwen wrote "Given that Rosa and Leo are both knights…" and then answered "Mia=knave, Leo=knight, **Rosa=knave**". It contradicted itself within a few lines, and it missed that Leo's statement would be false if they were both knights.

**Next:** a Colab notebook, a short trial run, then training.

---

## 2026-12-22: The Colab notebook

**Built:** `notebook.ipynb`, which runs our tested scripts in order: setup, an 8-step trial (at most $0.10), stage 1 on 2-person puzzles (at most $1.50), then the post-test. `progress.py` shows whether the judge's scores are rising. Checkpoints go to Google Drive, so a disconnect doesn't lose the run.

It hasn't been run on Colab yet. The trial will show the real speed, memory use and cost.

---

## 2026-12-22: First Colab try crashed

Training stopped during setup, before any judge calls, so it cost nothing. Colab comes with an old copy of `torchao`, a library we don't use, and the LoRA library refuses to run next to it. We got the same error on the Mac by installing that version, and removing it fixed it. The notebook now removes it during setup.

---

## 2026-12-22: The trial run works

Eight training steps on Colab's free T4 GPU: the first time the real Qwen, the GPU and Claude ran together.

| | Trial (8 steps) | Stage 1 at this rate (250 steps) |
|---|---|---|
| Time | 8 minutes (58 seconds a step) | about 4 hours |
| Cost | 3.7 cents | about $1.16 |
| Failed judge calls | 0 of 64 | |
| Answers cut off | 1 of 64 | |

**Not evidence of learning:** the average judge score was 0.17 in the first 4 steps and 0.29 in the last 4. Those were different puzzles, only 32 attempts each, and the learning rate was still warming up. We need many more steps to see a real trend.

**Memory is tight.** At step 4 the GPU briefly ran out, then recovered. We added a setting that wastes less GPU memory. If a run does crash, it resumes from the last checkpoint, at most 25 steps back.

**API spending so far:** about 9 cents.

---

## 2026-12-22: 🎬 Stage 1 isn't learning

After 103 of 250 steps (48 cents), the reward hasn't improved. It includes the 0.2 bonus for a clear answer.

| Steps | Average reward | Answers cut off |
|---|---|---|
| 1–25 | 0.38 | 4% |
| 26–50 | 0.33 | 5% |
| 51–75 | 0.39 | 1% |
| 76–95 | 0.40 | 1% |
| 96–103 | **0.26** | **23%** |

- **It isn't overtraining on single puzzles.** The run hadn't finished its first pass through the 300 puzzles, so none had been repeated. Memorizing would also push the training reward up, and it stayed flat.
- **Often there was nothing to compare.** GRPO learns from the gaps between attempts at the same puzzle. In 24 of 103 steps, all the attempts scored almost the same, mostly because they were all wrong.
- **Each update is noisy.** It rests on only 2 puzzles with 4 attempts each.
- **The last 8 steps got worse:** longer answers and more cut-offs. That is a short stretch, so it could partly be chance.

The noise and the missing gaps are our best explanation, not proven yet. **Recommended:** stop, read the saved attempts, then restart with more attempts per puzzle and a lower learning rate.

---

## 2026-12-22: 🎬 Why stage 1 failed: "both knights" every time

Reading all 840 saved answers showed what the averages hid. **Qwen had stopped solving puzzles and was giving nearly everyone the same answer.** This replaces our first explanation above.

| Steps | Most common answer | Judged right |
|---|---|---|
| 0–14 | 48% knight/knave | 27% |
| 15–29 | 58% knight/knight | 28% |
| 30–44 | **96% knight/knight** | 12% |
| 45–59 | **96% knight/knight** | 25% |
| 60–74 | 88% knight/knight | 33% |
| 75–89 | 52% knight/knight | 28% |
| 90–104 | 31% knave/knave | 27% |

- **Why the score looked flat:** about a quarter of the training puzzles really are "both knights", so the shortcut is right about as often as untrained Qwen was. "Judged right" mostly followed how many such puzzles came up.
- **Why nothing pulled it back:** once all 4 attempts say the same thing, there's no better attempt to learn from.
- **Likely cause:** in the first 20 steps, "both knights" happened to earn the most reward. With only 2 puzzles per update and a high learning rate, that small lead snowballed.
- **The judge wasn't fooled.** It matched the answer key on 827 of 840 answers (98.5%), and gave the shortcut's reasoning low marks. The problem was how we trained.

A real example, with Qwen's answer "both knights":

> Jack says: "Iris and I are different types."
> Iris says: "Jack and I are different types."

If they were both knights, both statements would be false.

**Changes for the second try**, starting again from the original Qwen:
- 4 puzzles per update instead of 2, so one lucky puzzle matters less.
- Learning rate 0.00003 instead of 0.0001, so each change is smaller.
- Training stops by itself if 70% of the last 5 steps' answers are the same. This doesn't use the answer key. On the first run's answers, the same check would have stopped at step 29.
- `progress.py` now shows the most common answer.

We dropped the idea of 8 attempts per puzzle: before the shortcut took over, 31 of the first 50 puzzles already had both right and wrong attempts.

**Plan:** 75 steps, 1,200 judge calls, about $0.70 and at most $0.85. **API spending so far:** about 58 cents.

---

## 2026-12-22: 🎬 What other people's experiments say

Before paying for a second try, we looked for earlier work. **It says the 75-step plan above would very likely fail too, so it's on hold.**

The closest match is [Chen et al., 2025](https://arxiv.org/abs/2505.17988): the same Qwen2.5-1.5B family, the same kind of puzzle, and GRPO. They used an answer key as the reward. Average accuracy on 4 to 8 people:

| Their setup | Accuracy |
|---|---|
| Qwen2.5-1.5B-Instruct, untrained | 2% |
| The same model after GRPO alone | 32% |
| Qwen2.5-1.5B base, after 846 worked solutions from a stronger AI | 0.2% |
| The same, then GRPO | **82%** |

- **So a model this small can learn these puzzles,** including 8-person ones it never trained on (65%).
- **Worked solutions first made the biggest difference, but only together with GRPO.** On their own they didn't help in that test.
- **Our run was tiny next to theirs.** They used 1,024 attempts per update; we used 8, and planned 16. Their learning rate was 0.000005; ours was 0.0001. One of their updates would cost us about 60 cents in judge calls, and the 125 updates behind the 82% about $74.
- [Logic-RL](https://arxiv.org/abs/2502.14768) took a 7B model from 19% to 89%, with 3,600 steps. They also warn that simple training collapses into shortcuts, as ours did.

Our remaining credit (about $4.40) pays for roughly 7,600 judge calls, so copying their GRPO stage isn't possible.

---

## 2026-12-24: 🎬 New plan: lessons first, then RLAIF. Is there enough RLAIF to matter?

**Plan:** Claude writes worked solutions and Qwen trains on them. Then Qwen makes 8 attempts per puzzle, Claude grades them, and Qwen learns to prefer the good ones (DPO). A copy trained on randomly chosen pairs shows whether Claude's grades caused the gain. First we rehearse all of it for free, with code-written lessons and the answer key as a stand-in grader, and throw that model away.

**What similar studies gained from this kind of feedback:**

| Study | Model and task | Accuracy before → after |
|---|---|---|
| [Qi et al., 2026](https://arxiv.org/abs/2606.01075) | Gemma 4B, 2–3 person puzzles, perfect grader | 62% → 78% |
| Same | Qwen2.5-7B, 2–3 person puzzles, perfect grader | 41% → 59% |
| Same | Gemma 1B, 2–8 person puzzles, grading itself | 8% → 8% |
| [Hard-negative DPO, 2025](https://arxiv.org/abs/2512.19728) | Qwen2.5-1.5B after lessons, math, about 10,000 chosen pairs | 76% → 80% |
| [Learning-rate study, 2026](https://huggingface.co/NiteeshSK/math_square) | Qwen2.5-1.5B after lessons, math | 48% → 47% at best |

- **For us:** big gains on these exact puzzles, and an accurate grader (Claude matched the key on 98.5% of answers).
- **Against us:** our model is smaller, and the two math studies with its exact size gained little or nothing. The 1B model that started at 8% didn't improve, so the lessons have to work first.
- **Changes:** grade about 750 puzzles instead of 300, and test each puzzle 5 times. In a rough simulation, one try per puzzle caught a true 6-point gain only 31% of the time; five tries caught it 93% of the time.

---

## 2026-12-24: Switching to Qwen2.5-3B, and the lessons are built

**Decision:** the goal is for Qwen2.5-3B-Instruct to solve these puzzles with high accuracy and sound logic. In [one study](https://arxiv.org/abs/2610.00991) the untrained 3B model scored 55% on knights and knaves against 30% for 1.5B (majority vote of 160 answers). It needs its own "before" test; the 19% belongs to the 1.5B model.

**🎬 The method we'll teach:** try every combination of knights and knaves, check each statement, stop at the first contradiction, and keep the one case that fits. Example:

> Case 1: Ben=knight, Dan=knight
> - Ben's statement: Dan is a knight. False, from a knight: contradiction.
>
> Case 2: Ben=knight, Dan=knave
> - Ben's statement: Dan is a knave. True, from a knight: fits.
> - Dan's statement: Ben is a knight and Dan is a knave. False, from a knave: fits.
> Every statement fits.

**Built:** `lessons.py` writes these solutions with code, and `teach.py` trains on them. All 1,600 solutions we checked reach the right answer. Training uses 2- and 3-person puzzles, so 4-person puzzles, with 16 cases instead of 8, still test whether the method carries over.

**Also changed:** answers can now be 1,536 tokens long instead of 768, because a full 4-person solution takes about 1,200. The new "before" test uses the same limit, so the comparison stays fair.

---

## 2026-12-24: Code writes the real lessons

**Decision:** the code-written lessons are no longer just a rehearsal. They replace the plan to have Claude write them. They're free, always correct, and never use the saved answer key: the code reads who said what and tries every case itself. All the remaining credit can go to Claude's grading in the RLAIF stage.

**🎬 The limit, and why RLAIF exists:** this only works because the puzzles have exact rules that code can follow. No code could write perfect example summaries, so there you'd need a person or an AI.

**If the lessons work very well,** 2- and 3-person puzzles may leave little for RLAIF to improve. We'd then use it on bigger puzzles and keep an even bigger size for the final test.

**New names:** the puzzles now use some new names. The logic of every puzzle is unchanged. The old set is in `results/puzzles_1.5b/`, because the 1.5B results refer to it. The Colab output of the failed run is saved in commit 4f9273b.
