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
