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

---

## 2026-12-24: 🎬 The official "before" for Qwen2.5-3B

On the 420 test puzzles, untrained, on Colab (37 minutes, free):

| | Accuracy | Random guessing | Clear answer |
|---|---|---|---|
| 2 people (20 puzzles, 5 tries each) | 48.0% ±10.4 | 25% | 97% |
| **3 people (200 puzzles)** | **25.5% ±6.1** | 12.5% | 98% |
| **4 people (200 puzzles)** | **17.5% ±5.3** | 6.25% | 99% |
| All | 22.8% ±3.9 | | 99% |

- **Format isn't the problem.** 99% of answers are clear and none were cut off, so nearly every miss is a wrong answer.
- **The practice puzzles ran a bit high:** 36% on 50 three-person puzzles, against 25.5% here. The larger test is the number to trust.
- The GPU briefly ran out of memory twice and recovered. All 500 answers were saved.

**The lesson trial also worked:** 32 lessons, about 20 seconds a step, so the full 1,500 lessons twice should take about an hour.

---

## 2026-12-24: 🎬 The lessons worked

After about an hour of free training on 1,500 code-written solutions, on the 100 practice puzzles:

| | Before | After lessons |
|---|---|---|
| 2 people (10 puzzles, 5 tries each) | 44% ±23 | **100%** |
| 3 people (50 puzzles) | 36% ±13 | **98% ±4** |
| 4 people (40 puzzles), **never studied** | 20% ±13 | **52.5% ±16** |

- **The method carried over to a bigger size.** Four people means 16 cases, and Qwen had only ever seen 8. None of these puzzles share their logic with a lesson.
- **It isn't reliable there yet.** 12% of the 4-person answers were cut off. We still need to read the wrong ones to see why.
- **Not the final result.** These are the practice puzzles. The official "after lessons" score comes from the 420 test puzzles.

**What this means for RLAIF:** there's almost nothing left to improve on 2 and 3 people. Four people is the right place for it: Qwen gets about half right, so there are good and bad attempts to compare.

---

## 2026-12-24: 🎬 Where is RLAIF really worth using?

**Not for getting these puzzles right.** Code writes perfect lessons and checks answers for free, so RLAIF would be the more expensive way to do the same job.

**The best candidate is explaining a solution to a person.** The lessons made Qwen accurate but robotic: it lists every case. A good explanation has no single right version, so code can't grade it. Code can still check the final answer, which shows if Qwen starts writing nicer explanations that are wrong.

**Question:** does Claude's feedback improve Qwen's explanations more than cheaper methods do?

| Compare | What it tells us |
|---|---|
| Just asking for a clear explanation | Is there a problem to solve? |
| Training on explanations Claude wrote, for the same money | Does feedback beat lessons? |
| **RLAIF:** Claude compares Qwen's own explanations | The method being tested |
| The same training on random preferences | Did Claude's judgment cause the gain? |

RLAIF counts as useful only if it beats the first two. If it doesn't, that's the finding.

**Step 1, free:** Qwen explains 20 puzzles (ten with 3 people, ten with 4) in three setups, twice each. It explains solutions it worked out itself after the lessons. This first check uses only puzzles it solved correctly, so a bad explanation means bad explaining; the final test will use every puzzle. A person then rates 40 pairs without seeing which setup wrote them.

**We stop there if** plain asking is already good enough, or Qwen's two tries are nearly always equally good or bad, which leaves nothing to learn from. The ratings also become the test for Claude: it must agree on about 3 in 4 pairs before we pay for training.

**Dropped before running it,** for the better idea below.

---

## 2026-12-24: 🎬 New RLAIF experiment: islands with a secret rule

**Where it comes from:** [Machina Mirabilis](https://michaelhla.com/blog/machina-mirabilis.html), the post that inspired this project. Its author trained a model on text from before 1900, showed it experiments that old physics couldn't explain, and asked which assumption must be wrong. An AI judge scored the explanations. The author warns that the model probably learned to fool the judge a little.

**Our version:** Qwen knows that knights tell the truth and knaves lie. Then the clues stop fitting:

> Rosa is a knight and Kira is a knave.
> - Rosa, on a sunny day, standing in a crowd, says: "Lemons are sour."
> - Rosa, on a rainy day, standing alone, says: "The sun is dark."
> - Kira, on a rainy day, standing alone, says: "Fish live in water."

On rainy days, everyone swaps. Qwen has to notice, find the simplest rule that explains every clue, and predict what people will say next.

**Why not a classic puzzle with a third type of person?** Qwen may have read about those. Here code picks the rule and the clues at random, so an island can't simply be remembered. We still can't say Qwen invents ideas nobody has had; we can test whether it works out a rule from evidence.

**How we know it isn't just nice words:** a real discovery predicts what happens next, and code checks the predictions. Guessing gets all four right 6% of the time. Every island has exactly one simplest rule that fits, and a test proves it from the text alone.

**The free check:** 20 islands, 4 tries each, for the original Qwen and the one trained on lessons. RLAIF needs islands where some attempts are right and some are wrong.

**Colab paused us:** we hit the free GPU limit during the official "after lessons" test, after about 350 of 500 answers. The answers never appeared in Drive. The likely reason is that our script kept the file open for the whole run, and Drive may only upload a file once it is closed. The scripts now close it after every batch.

## 2026-12-24: 🎬 Claude tried the islands and exposed unfair puzzles

Before paying Claude to judge Qwen's attempts, we checked that Claude can find the secret rules itself. Claude Haiku 5.5 (the model we plan to use as the judge) got 20 islands on the user's normal Claude plan, so it used no API credit. It saw only the puzzle, with no tools and no answers.

- **First try: 16 of 20.** We read all four misses. In each one, Claude's rule fit every clue. On one island every clue happened to be true, so "everyone tells the truth now" was a fair answer. Our puzzles never said what kinds of secret rules were possible.
- **Fix:** the puzzle now says that one thing about the scene makes people switch, and that it affects only knights, only knaves, or everyone. The solver still has to find what it is and who it affects.
- **Second try: 19 of 20**, with the same islands and the new wording.

**What this doesn't show:** solving a puzzle isn't the same as judging someone else's reasoning. Right predictions also don't always mean the written rule is right: in the first try, one answer predicted everything correctly but wrote its rule backwards, and in the second, one gave a rule that was too narrow. This was one try per island.

## 2026-12-24: 🎬 Qwen knows ice is cold, until a knave says it

We ran the original Qwen2.5-3B on a Mac (free) to ask: does it know which clue sentences are true?

| Who says the sentence | Judged correctly (one-word answers) |
|---|---|
| Nobody, just the sentence | 20 of 20 |
| A knight | 18 of 20 |
| A knave | 10 of 20: it called all 20 false, even "Ice is cold" |

"Knaves lie" beats what it knows, although the prompt said the old rules had changed.

**Then a quick try at easier islands:** one thing varies, no distraction, no hint about what kind of change to look for, and predictions about new people. It could think step by step.

| Clues | All 4 predictions right | Just followed the old rules |
|---|---|---|
| Sentences such as "Ice is cold" | 1 of 15 | 6 of 15 |
| "Says something true" | 1 of 15 | 12 of 15 |

Guessing gets about 1 in 16. At least one of the two right answers came with a wrong rule. So the original Qwen shows no sign of finding these rules, and wrong facts aren't the only problem. This is a small test, and the lesson-trained Qwen hasn't been tried.

**A mistake we caught:** the first version of this test showed the same island every time but graded it against 15 different answers. We threw out those scores, fixed it, and ran it again.

## 2026-12-24: 🎬 A better prompt helps the original Qwen, not the lesson-trained one

Same 15 easy islands, one try each, all on a Mac for free. Prompt A (the user's idea) says the surroundings can change how people behave, so don't assume the old rules. Prompt B adds a nudge: first decide whether each sentence is really true, then compare it with the old rules.

| All 4 predictions right | Original Qwen | Lesson-trained Qwen |
|---|---|---|
| Prompt A | 2 of 15 | 2 of 15 |
| Prompt B | 3 of 15 | 0 of 15 |

Guessing gets about 1 in 16. If we also count final answers that left out the "Predictions:" label, the original gets 5 of 15 with prompt B, the trained one gets 3 with prompt A, and the other two scores don't change. We chose that looser count after seeing the answers, so it needs a fresh test.

**What we read:** the original reasons through the clues but often runs out of room or never gives a clear final answer. The trained one often skips the reasoning or copies its lesson style ("Case 1... fits") where it makes no sense. With prompt B it wrote a correct rule for the beach island and still predicted wrongly.

**Fact check for the trained model:** 20 of 20 alone, 18 of 20 from a knight, 13 of 20 from a knave (the original got 10).

**Lean for now:** use the original Qwen for the islands. These are tiny tests, so the next one needs more islands.

## 2026-12-25: 🎬 Just asking "what changed?" doesn't fix the lesson-trained Qwen

The user's idea: drop the predictions and ask only for the reasoning. We gave the trained Qwen the same 15 easy islands and four short guiding questions, ending with "So what changed on the island?" Claude read all 30 answers against the real rules.

| Clues | Named the right cause and who it affects |
|---|---|
| Sentences such as "Ice is cold" | 1 of 15 |
| "Tells the truth" or "lies" | 0 of 15 |

**What went wrong:** it misread the clues (wrong person, wrong weather), called normal behavior strange, repeated itself, or slipped back into listing cases, even though the prompt said not to. A few answers found the right cause but got who it affects wrong.

**What it suggests:** wording alone won't fix this. We didn't try this prompt on the original Qwen, so we can't say how much of the problem comes from the lessons.

## 2026-12-25: 🎬 "Reason like a person" is too hard for Qwen right now

New idea for RLAIF: teach Qwen to explain a puzzle by finding the key clue instead of listing every case. RLAIF needs some good attempts to pick from, so we checked that first, for free on a Mac. Ten practice puzzles (4 with 2 people, 6 with 3), two tries each. The prompt banned case lists and showed one good example.

| Setup | Final answer right |
|---|---|
| Trained Qwen solves it | 6 of 20 |
| Trained Qwen is given the answer and explains it | 16 of 20 |
| Original Qwen is given the answer and explains it | 14 of 20 |

**The answer line hides bad logic.** Claude read all 60. Only a handful were sound, all on 2-person puzzles. None of the 36 explanations of 3-person puzzles held up. Several argued for one answer, then wrote the given one at the end: "Jack must also be a knight. Thus, the answer is: Tara=knave, Jack=knight."

**Decision:** don't spend API credit on this. There are too few good attempts for Claude to pick.

## 2026-12-25: 🎬 The lesson habit is too strong, even on 2-person puzzles

The user suggested trying explanations on 2-person puzzles only. We gave the trained Qwen 10 of them with the answer included, 4 tries each, a new example, and the instruction not to list cases.

**Almost every try listed cases anyway.** One or two started out sounding like a person ("If Ava were a knave... a knave cannot say something true, contradiction. So Ava is a knight"), then went back to cases. So there are almost no natural explanations for Claude to pick.

**Lesson learned:** 1,500 worked solutions in one style made Qwen accurate, and also made that style very hard to turn off. RLAIF picks among things a model already does; it can't pick what never shows up.

## 2026-12-25: 🎬 Back to the original pitch: right answers with bad logic

The user went back to the first pitch for this project: "small models often guess right while writing contradictory reasoning, and the judge catches it." So code would check the answer, and Claude would check the reasoning. We tested whether the problem is real, for free on a Mac: the original Qwen2.5-3B, ten 2-person practice puzzles, 4 tries each, answers capped at 600 tokens.

- Right answer: 9 of 40. Another 13 tries hit the length cap, so this isn't a fair accuracy score.
- Claude read the 9 right ones. About 3 had logic that holds up, give or take a small slip. About 6 didn't.
- Example: "Since both cases are consistent, we need to determine which one... The only consistent scenario is when both are knights."

**The experiment this suggests:** train one copy of Qwen on its own right answers, and another on right answers whose reasoning Claude also approved. If the second one reasons better on new puzzles, that's what the AI feedback added.

---

## 2026-12-25: 🎬 How much good reasoning was in the first training run?

We went back to the 840 saved answers from the first run (Qwen 1.5B, 2-person puzzles). Claude had already graded them, so this was free.

- **214 of 840 answers were right. Only 5 of those 214 (2%) got 7 or more out of 10 for reasoning.** Most got 2 or 3.
- All 5 good ones used the same kind of clue: "X and I are both knaves", one of the easiest, because a knight can never say it.
- Before any training, the same model had 12 right answers out of 40, and none reached 7.
- We read the 5 good ones and 6 of the low-scored ones. The grades looked fair.

**What it means:** right answers with bad logic are very common, so there is a real problem for an AI judge to catch. But a filter can only keep good reasoning that exists, and the 1.5B model produced almost none. The 3B model looked better (about 3 of 9 right answers, by our own reading), but that is a tiny sample. Before building the filtering experiment, we need to count how many good answers the 3B model gives, and on how many kinds of puzzle.

---

## 2026-12-25: 🎬 The 3B model does give us good reasoning to learn from

The original Qwen 3B tried 40 new two-person puzzles, 4 times each, on the Mac (free, about 20 minutes). We raised the length limit from 600 to 1,000 tokens, and nothing was cut off.

- **73 of 160 tries were right (46%)**, spread over 28 of the 40 puzzles. This matches the official "before" score of 48%. The earlier 9 of 40 was low partly because answers were cut off.
- We read one random right answer from each of those 28 puzzles. **About 10 had good logic (2 of them borderline) and about 18 didn't.** This is our own reading; Claude hasn't graded them yet.
- 4 of the 10 good ones used the easy "X and I are both knaves" clue. The other 6 had different clues, so the good reasoning isn't limited to one trick.
- A great example of a lucky answer (train-0160): "both scenarios are logically consistent, we should choose one based on the problem's typical solution format."
- **Weak spot:** 14 of the 40 puzzles have the answer "both knaves", but only 3 of those 56 tries were right. Training on Qwen's right answers would show it few of these, so we'd have to balance the examples.

**Next:** have Claude grade the 73 right answers and see whether it agrees with our reading.

---

## 2026-12-25: 🎬 Claude can spot lucky answers

Claude Haiku graded the reasoning in all 73 right answers, using the judge's usual instructions. This ran on the normal Claude plan, so it used no API credit. We had saved our own ratings of 28 of them beforehand.

Counting 7 out of 10 or more as good logic:

| Our rating | Claude passed | Claude rejected |
|---|---|---|
| Good (10) | 5 | 5 |
| Bad (18) | **0** | **18** |

- **Claude never passed an answer we rated bad.** It was stricter than us on the good ones. In at least one case (0024) it caught a real slip we had let go; in another (0149) its complaint looks partly wrong.
- **Overall, 18 of 73 right answers passed (25%).** So three quarters of Qwen's right answers would teach it shaky logic.
- **Weak spot: variety.** Those 18 come from only 10 of the 40 puzzles, and 10 of the 18 use the easy "X and I are both knaves" clue.

**Design choice for the comparison:** for every example Copy B studies, Copy A gets a random right answer to the *same puzzle*. Otherwise B would also be studying easier puzzles, and we couldn't tell what caused a difference.

---

## 2026-12-25: 🎬 1,200 tries: three out of four right answers have weak logic

The original Qwen 3B tried all 300 two-person training puzzles 4 times each (free, on the Mac). Claude graded every right answer through the normal plan (no API credit).

| | Count |
|---|---|
| Tries | 1,200 |
| Right answers | 511 (43%) |
| **Right, and Claude approved the logic (7/10 or more)** | **128 (25% of the right ones)** |

- **Variety is better than in the first 40:** the 128 cover 83 puzzles, and 51 use the easy "X and I are both knaves" clue. But many puzzles are the same logic with different names: there are only 21 distinct logic patterns.
- "Both knaves" is still Qwen's blind spot: 27 of 300 tries right on those puzzles.
- We read 6 newly approved answers. All held up apart from small slips.
- **A problem with the Copy A plan:** if A gets a random right answer to the same puzzle, about two thirds of its answers would be ones Claude also approves. A and B would study nearly the same thing, so we probably couldn't see a difference.

---

## 2026-12-25: 🎬 The RLAIF training is built: pairs, not single examples

**How it works (DPO with AI feedback):** Qwen sees two of its own right answers to the same puzzle. Claude scored one's logic at least 2 points higher. Training makes that one a little more likely and the other a little less likely. Both answers are right, so an answer key couldn't choose between them.

- `pairs.py` made **188 pairs** from 99 puzzles and 26 logic patterns, with at most 15 pairs per pattern.
- `prefer.py` trains on them. A tiny test model learned to prefer the chosen answers.
- **The Mac is too small for this training.** It ran out of memory, so training moves to Colab.
- **Order:** train the RLAIF copy, then compare it with the original on new 2-person puzzles and on 3-person ones, which it never practices. Only if it improves do we train the coin-flip copy, to show that Claude's feedback was the reason.
- **Watch for:** only 5 of the 188 pairs come from "both knaves" puzzles, already a blind spot. Winning answers are also about 7% shorter, so we should check that Qwen isn't just learning to write less.

---

## 2026-12-26: The Colab trial works

A 16-pair trial of the RLAIF training finished on Colab: 2 steps in 41 seconds, with no memory problem. The full run should be about 72 steps, or roughly 25 minutes.

The trial only checks that training runs. The loss stayed at 0.6931 (a coin flip) because the first step has a learning rate of 0, so nothing had changed yet when step 2 was measured.

---

## 2026-12-26: 🎬 First RLAIF run: it learned Claude's taste, but not better logic

The full run finished on Colab (72 steps). Late in round 1, Qwen favored the answer Claude scored higher on 74% of pairs it hadn't trained on yet. That didn't carry over to new puzzles.

On the 100 practice puzzles (140 answers), with Claude grading every right answer on the normal plan:

| | Before | After RLAIF |
|---|---|---|
| Right answers | 48 | 45 |
| **Right with good logic (7/10 or more)** | **5** | **4** |
| Average logic score of right answers | 4.4 | 4.3 |
| Unreadable final answers | 4 | 9 |
| Average length (characters) | 2,232 | 2,614 |

- **No improvement.** The differences are small enough to be luck. This test could only have shown a big change.
- **Qwen didn't learn to write less.** Its answers got longer. The unreadable ones we looked at were often typos such as "knav" and "knaven".
- **A flaw in our pairs:** 76 of the 188 "winning" answers (40%) scored below 7 themselves. They only beat something worse, so we were often teaching "bad over worse".
- We did not run the 420-puzzle test on this version.

## 2026-12-28: 🎬 New direction: teach Qwen to explain, not solve

An answer key can already teach solving. It can't say which explanation is clearest, so that is a better job for AI feedback. Qwen now reads a puzzle and its full solution and explains in 2-3 sentences why the answer is right.

The plan follows Google's Reddit-summary study (arXiv 2309.00267). Its "direct" version, where the AI scores each summary during training, beat the original model 74% of the time (65% at equal length). The version with a separate scorer got 68% (59%) with the same small judge. Our main differences: far less practice, four explanations scored together, and Claude as the judge.

**Step 1, no training.** 50 training puzzles, 4 explanations each, scored 1-10 twice by Claude Haiku 5.5 with the order reversed. No API credit used.

- Average score 3.7 of 10. Claude found a false step in 98 of 200 explanations both times it checked, even though Qwen was given the solution.
- Only 7 of 50 puzzles had an explanation averaging 7 or more.
- 44 of 50 puzzles had a gap of at least 2 points between best and worst.
- Scores moved by 1 point on average when the order changed (correlation 0.69). No position was clearly favored.
- Claude misses some mistakes: an 8.5 explanation says all three people tell the truth, though one is a knave.
- The lesson-trained Qwen did worse on the same 10 puzzles: 3.2 against 4.0. It slips back into listing cases.

Still open: whether a person agrees with Claude's scores (30 blind pairs), and whether Qwen needs good examples first, as Google's model had.

To fix before training: the filter for puzzles whose logic also appears in the tests removed nothing in this run.

---

## 2026-12-28: A stricter grading prompt catches more mistakes

The new prompt makes Claude look for false steps first, gives it the facts of the answer, and caps any explanation with a false step at 3 out of 10. Same 200 explanations, each graded twice by Claude Haiku 5.5, on the Claude plan (no API credit).

On 20 puzzles with hand labels (46 explanations with a false step, 22 clean, 12 unsure and left out):

| | Old prompt | Strict prompt |
|---|---|---|
| False steps caught, per grading | 81 of 92 | 85 of 92 |
| Clean ones wrongly flagged, per grading | 1 of 44 | 4 of 44 |

On all 200:

| | Old prompt | Strict prompt |
|---|---|---|
| Average score | 3.7 | 2.6 |
| Agreement between repeats (correlation) | 0.69 | 0.78 |
| False step found both times | 98 | 116 |
| Puzzles with an explanation averaging 7+ | 7 of 50 | 1 of 50 |
| Puzzles with a best-worst gap of 2+ | 44 of 50 | 39 of 50 |

- **It is better, not perfect.** The explanation that wrongly says all three people tell the truth had scored 8 and 9. The strict prompt gave it 2 once and 8 once, so one grading can still miss it. We also saw one false step it missed both times.
- **Qwen is the bigger problem.** At least 116 of 200 explanations look wrong, and almost none are good. RLAIF would mostly be choosing between bad ones.
- We don't have a record of who made the labels, so they need a spot check before we quote these numbers in the video.

---

## 2026-12-28: 🎬 The first 10 example explanations

Before RLAIF, Qwen will study good explanations, as Google's summary model did. The first 10 are in `results/examples/write_these.md`.

- **Who wrote them:** Ojas, with help from an AI that isn't Claude. The video should not call them human-written.
- **Claude checked the logic in the chat.** Two needed fixing. One said a knave's statement "cannot be true" when it was true, the same kind of slip Qwen makes. The other skipped a step. Claude suggested wording for one sentence in #6.
- **New length rule:** at most 75 words, with no sentence limit. Qwen's instructions must change to match (they said 2-3 sentences and 60 words).
- **Overlap filter rebuilt:** `results/examples/pick.py` compares puzzles by truth table. It leaves 1,055 three-person puzzles, plus 300 two-person ones that it doesn't filter.

Next: 40 more, in `results/examples/write_these_2.md`.

**Update, same day:** 20 of 50 examples are done. All of puzzles 1-10 in the second file were rewritten and pass the logic check. The (true)/(false) labels were removed from puzzles 11-40 there, so the reasoning has to come from the statements.

**Update, same day:** all 50 examples are written. Claude read through the logic of the 40 in the second file and found no false steps. #13 was over the 75-word limit, so Ojas shortened it. Claude reworded one loose sentence each in #23 and #27, with Ojas's OK.

---

## 2026-12-28: The script for training on the 50 examples

`explain.py` trains Qwen on the 50 examples and makes it explain the 50 step 1 puzzles (4 tries each) before and after. None of those puzzles are in the examples. The Colab cells are in section 8 of the notebook. It has only been tested on a tiny random model, not on the real Qwen yet.

- The prompt now allows 75 words instead of 2-3 sentences and 60 words, so step 1's scores are not the "before". Qwen has to write a new one.
- `grade_strict.py` can now grade any file from `explain.py`, on the Claude plan.
- For scale, Google's summary model studied about 117,000 examples (arXiv 2309.00267). We expect 50 to help the style more than the logic.
- Our own cutoff: under 60 of 200 explanations with a false step means go on to the RLAIF trial. A small drop means more examples. No drop means trying two-person puzzles.

---

## 2026-12-28: 🎬 The 50 examples changed Qwen's style but made its logic worse

Qwen trained on the 50 examples on Colab, then explained the same 50 unseen puzzles as before, 4 times each. Claude Haiku 5.5 graded everything twice with the strict prompt, on the Claude plan.

| | Before | After |
|---|---|---|
| Typical length (median words) | 90 | 57 |
| Over 75 words | 132 of 200 | 22 of 200 |
| False step found both times | 122 of 200 | 179 of 200 |
| Same, two-person puzzles only | 17 of 40 | 33 of 40 |
| Average score | 2.6 | 1.9 |
| Explanations averaging 7+ | 1 | 7 |

- The score drop is bigger than chance: 0.63 points, 95% range 0.35 to 0.90 over the 50 puzzles.
- Qwen copied the "suppose the opposite" format without the logic. Example: "Suppose Kobe is a knave. His statement that at least one of him and Leo is a knight would then be false, making Leo a knight." It would make Leo a knave.
- Part of the rise may be that Qwen now makes specific claims, which can be wrong, where before it was often vague. We haven't measured that.
- Two-person puzzles got worse too, so switching to them is not a fix by itself, as we had planned.
- RLAIF should not start from this model. Only 5 of 50 puzzles have an explanation averaging 7+.

---

## 2026-12-29: 🎬 Why the lesson-trained Qwen misses 4-person puzzles: it stops at 8 cases

Idea from Ojas: go back to the lesson-trained Qwen and use RLAIF on 4-person puzzles, where it got 21 of 40 right. First we read those 40 practice answers with code (`results/3b_dev_after_lessons.jsonl`).

- **Its logic is nearly perfect:** 804 of 805 readable true/false checks were right.
- **It doesn't check enough cases.** A 4-person puzzle has 16. The lessons had at most 3 people, so 8 cases, and 25 of the 40 answers list exactly 8.
- **So it depends on where the answer is.** Right on 17 of 20 puzzles when the real answer is in the first 8 cases, and 4 of 20 when it is in the last 8.
- **Then it makes something up.** In 12 of the 14 wrong answers, no case it checked had worked, but it still wrote something like "Only case 1 works."
- The other 5 misses were cut off because it kept repeating cases.

This is a habit Claude could spot without an answer key. A few 4-person lessons would probably fix it too, so that is the fair comparison for RLAIF.

**Can Claude catch this without the key? Yes.** Claude Haiku 5.5 graded the 40 answers twice each with the unchanged training prompt, on the Claude plan (`results/judge_4_people/`).

- Its own solution was right 80 of 80 times, and its right/wrong verdict matched the key 80 of 80 times.
- Average reward: 0.69 for right answers, 0.09 for wrong ones, 0.07 for cut-off ones. No wrong answer beat a right one. Repeat scores differed by 0.05 on average.
- **Its explanations are less reliable.** In roughly 9 of the 19 bad answers, it blamed Qwen for misquoting a statement. Qwen was really listing the facts of that case, as the lessons taught it. This makes the reasoning score noisy and needs a prompt fix before training.

**The judge prompt is fixed.** Claude now knows that "Bo is a knight and Cy is a knave" describes the case being tested. Same 40 answers, two gradings each:

| | Old prompt | Final prompt |
|---|---|---|
| Main complaint is about Qwen's wording (counted by keyword) | 42 of 80 | 9 of 80 |
| Verdict matches the key | 80 of 80 | 80 of 80 |
| Reasoning score, right answers that stop at 8 cases | 5.3 | 5.9 |
| Same, right answers that go past 8 (only 5 answers) | 6.4 | 7.2 |

A milder first fix only got the complaints down to 30, so it was made stronger. On 40 answers from the original Qwen, the verdict matched our checker 38 times. In the other two, Claude accepted answers our checker can't count: one had the typo "knigh", and one changed its answer several times.

**New training puzzles:** `make_train_4.py` wrote 400 four-person puzzles to `data/train_4.jsonl`. None has the same logic as a dev or test puzzle, compared by truth table. The real answer is in the first 8 cases for 207 of 400, so stopping early works only about half the time. The most common answer covers 34 of 400.

Next: the "before" score on the 200 four-person test puzzles.

---

## 2026-12-30: 🎬 The "before" score on 4-person puzzles: 61.5%

The lesson-trained Qwen (`final`) answered all 200 four-person test puzzles on Colab, one try each. Answers are in `results/test_4_before.jsonl`.

- **123 of 200 right: 61.5% ±6.8.** The 40 practice puzzles gave 52.5% ±15.7, so the two agree within their margins.
- **The 8-case habit is confirmed on five times more puzzles.** 141 of 200 answers list exactly 8 cases out of 16.

| Where the real answer is | Right |
|---|---|
| First 8 cases | 90 of 97 |
| Last 8 cases | 33 of 103 |

- Its logic is still nearly perfect: 3,763 of 3,777 true/false checks were right.
- Of the 77 misses, 69 never checked the real answer's case. In 66, no case had worked and it made up an answer anyway. 5 were cut off, 5 found the right case but wrote something else, and 1 was a logic slip.

So the number to watch after RLAIF is the last-8 row, not only the total.

**The RLAIF trial is built, but not run yet.** No API credit was spent.

- `train.py` can now train on `data/train_4.jsonl`, starting from the lesson-trained Qwen. It stops with a clear message if the puzzle file or adapter is wrong, before Claude is called.
- It learns from one answer at a time instead of four. The math is the same, but it needs less GPU memory, which matters because 4-person answers are long.
- `progress.py` now shows how many different cases Qwen checks. Repeated cases don't count. This shows whether the habit is changing without using the answer key.
- A full 16-case solution fits the length limit for 395 of the 400 training puzzles.
- All 121 tests pass, including real training steps on a tiny random model. The real Qwen on a T4 is still untested.

Next: the 5-step trial in notebook section 10. Expected cost is about $0.09, with a $0.20 limit. It will show the real speed, memory use and cost before a full run.

**The trial ran on Colab: 5 steps, 80 answers graded, no crash.**

| | Trial | 75 steps at the same rate |
|---|---|---|
| Cost | $0.077 | about $1.16 |
| Time | 18 minutes (about 3.6 per step) | about 4.4 hours |

- 4 of the 80 answers hit the length limit.
- The average reward per step was 0.68, 0.82, 0.96, 0.66 and 0.99. That is not a trend: each step uses different puzzles, and the learning rate was still warming up.
- A full run is long for a free Colab session, so its checkpoints have to be saved somewhere that survives a disconnect.

Next: read `attempts.jsonl` to see whether attempts at the same puzzle differ enough for Qwen to learn from.

**🎬 The teacher was rewarding the bad habit.** The trial's 80 answers (`results/rlaif4_trial/attempts.jsonl`) showed that Claude judged right or wrong correctly 80 out of 80 times, without the key. But its reasoning scores were noisy. It gave the same text 4, 5, 5 and 10, and sometimes wrote that Qwen "checked all 8 role assignments" when 4 people have 16.

The judge prompt in `judge.py` now says how many cases there are and scores how many were covered. The same 80 answers were regraded on the Claude plan, at no API cost (`verdicts_new_prompt.jsonl`):

| | Old prompt | New prompt |
|---|---|---|
| Right or wrong judged correctly | 80 of 80 | 80 of 80 |
| Average reasoning score, right answer with 8 cases or fewer | 7.6 | 4.0 |
| Average reasoning score, right answer with 13 to 15 cases | 7.9 | 7.4 |
| Right but incomplete answers scored 9 or 10 | 26 of 58 | 1 of 58 |
| Identical texts given different scores | 16 of 21 | 5 of 21 |

Twelve complete 16-case solutions written by code scored 10 eleven times and 9 once. The prompt was written after seeing these 80 answers, so new answers are the fairer test.

**Remaining problem: Qwen's attempts are too alike.** GRPO learns by comparing attempts at the same puzzle. For 8 of the 20 puzzles, all four attempts were the same text. With the new scores, only 9 of 20 puzzles have a reward gap above 0.1, and only 6 mix short (8 cases or fewer) and longer attempts. A full run now would probably learn slowly.

Next: a free Colab check, with no Claude calls, of whether a higher temperature gives more varied attempts without breaking the logic.

**The temperature check is built (`variety.py`, notebook section 11).** Qwen answers 24 training puzzles, four times each at temperatures 0.7, 0.85 and 1.0: 288 answers, no Claude calls. The report shows how often attempts differ in a way that can teach something, and whether the logic holds up.

The trial's answers, at 0.7, are the first reading: all four attempts identical for 40% of puzzles, something to compare for 45%, and 99.5% of the steps right. All 125 tests pass. The check itself still has to run on Colab.

**Moved to Kaggle.** Colab's free GPU limit ran out before the temperature test could run. `kaggle.ipynb` has only the setup and that test. It checks the GPU, the adapter files and the tests first, and stops with a message if something is wrong. Not yet run on Kaggle.

**The temperature test ran on Kaggle: temperature is not the answer.** 288 answers, no API cost (`results/rlaif4_trial/temperatures.jsonl`).

| Temperature | All 4 identical | Something to compare | Right | Steps right | Cut off |
|---|---|---|---|---|---|
| 0.7 | 29% | 42% | 74% | 99.2% | 7% |
| 0.85 | 38% | 33% | 77% | 99.9% | 2% |
| 1.0 | 21% | 50% | 75% | 99.2% | 2% |

With 24 puzzles these gaps could be luck (1.0 against 0.7 on "something to compare": between 8 points worse and 29 points better). But 1.0 did not break the logic, so there is no reason to avoid it.

**🎬 The useful signal is there, and it points the right way.** At each temperature, answers that went past 8 cases were right 93% to 95% of the time, against 61% to 66% for those that stopped by 8. Many puzzles gave a mix of both, which is what GRPO needs: compared with other attempts at the same puzzle, longer ones should score higher (estimated with a simple model of the new grading, not real Claude grades).

- When the true answer is in the first 8 cases, Qwen is almost always right already, so there is little to learn there.
- For 2 of the 24 puzzles, all 12 attempts stopped by case 8 and all were wrong. RLAIF can't reward a behaviour that never appears.
- Eight attempts per puzzle would give a useful gap on about 56% of puzzles instead of 43%, but with half as many puzzles per step. Four attempts is the better deal.
- Only 3 of 288 answers checked all 16 cases, so expect "keeps going until something fits" more than full proofs.

Proposed full run: temperature 1.0, 75 steps, 4 puzzles with 4 attempts each. Not approved yet.

**The full RLAIF run is built and approved, up to $1.50 (`kaggle_rlaif.ipynb`).** It is split in two so we can stop early:

- Part 1: steps 1 to 25, at most $0.55. Then a free check on 24 puzzles kept out of training, against the same puzzles before RLAIF.
- Part 2: steps 26 to 75, at most $1.50 for both parts together. Then the free 200-puzzle "after" test.

Prediction made before the run: about a 65% chance of some real improvement, from 61.5% to roughly 65-72%. The clearest sign would be on puzzles whose answer is in the last 8 cases (32% before).

`train.py` now has `--temperature` and `--pause-at`, saves every 5 steps, and won't pay again for a part whose checkpoints are present. All 127 tests pass. Not yet run.
