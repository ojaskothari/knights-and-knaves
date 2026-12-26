# Knights & Knaves: Teaching a Small LLM to Reason with RLAIF

Train a small open-source language model to solve logic puzzles using **reinforcement learning from AI feedback (RLAIF)**, where an LLM judge (Claude) is the only source of reward. Then measure whether the model actually got better at logic, or just got better at pleasing the judge.

---

## 1. The puzzle

On an island, **knights always tell the truth** and **knaves always lie**. Each person makes one statement. Figure out who is who.

**Example**

> Ava says: "Ben is a knave."
> Ben says: "Ava and I are both knights."

**Solution (by logic, not guessing)**

1. Suppose Ben is a knight. Then his statement is true, so Ava is also a knight.
2. But then Ava's statement ("Ben is a knave") must be true, which contradicts step 1.
3. So Ben is a knave. That makes Ava's statement true, so Ava is a knight.
4. Check: Ben (a knave) said something false ("Ava and I are both knights"). ✓

**Answer:** Ava = knight, Ben = knave

These puzzles come from logician Raymond Smullyan (*What Is the Name of This Book?*, 1978). In AI research, Knights & Knaves became a standard testbed for studying whether LLMs truly reason, and for reproducing DeepSeek-R1-style RL training on small models.

---

## 2. Where the puzzles come from

A Python script generates unlimited puzzles automatically:

1. Pick 2–4 names and secretly assign each one knight or knave.
2. For each person, pick a statement template (e.g. "X is a knight", "X and I are the same type", "At least one of X and Y is a knave").
3. Keep the statement only if it fits the speaker: true for knights, false for knaves.
4. Brute-force every possible role combination and keep the puzzle only if **exactly one** assignment works.

Result: as many puzzles as we need, each with a guaranteed-correct answer key.

**The fixed puzzle sets** (built by `make_data.py`, saved in `data/`)

| Set | 2 people | 3 people | 4 people | Total | Used for |
|---|---|---|---|---|---|
| `train` | 300 | 1,200 | 0 | 1,500 | RLAIF training |
| `dev` | 10 | 50 | 40 | 100 | Checking the judge before training |
| `test` | 20 | 200 | 200 | 420 | Measuring true accuracy |

- **No leaks:** a puzzle with new names is still the same puzzle, so no logical structure appears in more than one set.
- **Few 2-person puzzles exist:** only 63 distinct ones with our statement types. Training repeats 33 of them under different names, and the test set has just 20, so 2-person accuracy will be a rough number.
- **4-person puzzles are never trained on.** They test whether the skill carries over to harder puzzles.

---

## 3. Key concepts

| Term | Meaning |
|---|---|
| **Pretraining** | A model learns language by predicting the next word on huge amounts of text. |
| **Post-training** | Extra training on top of a pretrained model to shape how it behaves (instruction tuning, RL). |
| **Reinforcement learning (RL)** | The model tries, gets a score (reward), and shifts toward whatever scores higher. |
| **GRPO** (Group Relative Policy Optimization) | The RL algorithm used here (popularized by DeepSeek-R1). The model answers each puzzle several times, each answer is scored, and the model is pushed toward answers that beat the **group average**. No separate "critic" network is needed, so it's cheap enough for a free GPU. |
| **LLM-as-a-judge** | Using an LLM to grade another model's outputs. |
| **RLAIF** (RL from AI Feedback) | RL where the reward comes from an AI judge instead of humans. **This project.** |
| **RLVR** (RL with Verifiable Rewards) | RL where code checks the answer (e.g. an answer key). Not used here: our answer key is only for evaluation. |
| **Reward hacking** | The model learns to exploit the reward (e.g. please the judge) instead of actually getting better. |
| **LoRA** | A technique that trains a small set of extra weights instead of the whole model, so training fits on a free GPU. |

---

## 4. How the training works

**Student model:** `Qwen/Qwen2.5-3B-Instruct` (small, open weights, free for non-commercial use). The first runs used the 1.5B version.
**Judge:** Claude Haiku 5.5 (`claude-haiku-5-5`) via the Anthropic API

For each training step:

1. The student sees a puzzle and writes step-by-step reasoning, ending with `Answer: Ava=knight, Ben=knave`.
2. It does this **4 times** for the same puzzle.
3. Each attempt is scored:
   - **Judge reward (main signal):** Claude reads the puzzle and the student's work, works out the logic itself, and scores whether the reasoning is sound and the answer is right. **The judge never sees the answer key.** Claude rates the reasoning from 0 to 10. A right answer scores 0.3 (bad logic) to 1.0 (perfect logic), and a wrong one scores 0 to 0.3. So lucky guesses earn little, but a nearly right attempt still beats a hopeless one.
   - **Clear answer reward (small):** +0.2 for a final answer that gives everyone one role. It doesn't need the `Answer:` label.
4. GRPO compares the 4 attempts and pushes the model toward the ones that scored above average.
5. Each update combines 4 puzzles. Repeat over hundreds of puzzles.
6. **Shortcut check:** if 70% of recent answers are the same (such as "both knights" every time), training stops. This needs no answer key.

**The answer key is never a reward.** It also doesn't decide when to stop training or which checkpoint to keep; the judge's scores do. Training works as if no key existed, which is the situation RLAIF is meant for.

**Lessons come first.** Code works out example solutions from the statements, without reading the answer key, and the student trains on them. This works because the puzzles have exact rules. A task like judging a summary would need lessons from a person or an AI.

We use the key in two places only: to check the judge before training (on `dev`), and to measure true accuracy (on `test`). In a project with no key, a small set of hand-graded answers could do the first job.

---

## 5. The research question

> **Can an AI judge teach a small model to reason when there's no answer key to train on?**

Many real tasks, like grading an essay or an explanation, have no answer key. Knights & Knaves does have one, so we can hide it during training and then use it to check whether the judge's teaching worked: did the student learn logic, or learn to please the judge?

### What to measure

| Metric | How |
|---|---|
| **Judge score** | Claude's average score on the test puzzles, without the format bonus |
| **True accuracy** | % of the same test puzzles correct, checked against the answer key |
| **The gap** | Judge score rising while true accuracy doesn't = evidence of **reward hacking** |
| **Accuracy by difficulty** | 2 vs 3 vs 4 person puzzles, before vs after |
| **Judge errors** | Cases where the judge approved a wrong answer, or rejected a right one |
| **"Aha moment"** (bonus) | How often the student writes self-checks like "wait, let me check" over training (DeepSeek-R1 reported this emerging during RL) |

### Possible extension experiments
- **Harder generalization:** test on 5–6 person puzzles.
- **Judge strength:** compare a small judge (Haiku) vs a stronger one (Sonnet). Does a smarter judge catch more bad reasoning?

---

## 6. Setup: VS Code + GitHub + Colab

Training needs an **NVIDIA GPU**, which a laptop doesn't have. So:

- **VS Code:** write and edit code.
- **GitHub:** host the repo (code, README, results, charts).
- **Google Colab:** run training on a free T4 GPU, opening the notebook straight from GitHub.

### Step-by-step

1. **Anthropic API key**
   - Go to console.anthropic.com → Billing → add $5 credit (step 2 will show how far that goes).
   - API Keys → Create Key. Never commit this key to GitHub.
2. **Colab**
   - colab.research.google.com → open the notebook from your GitHub repo.
   - Runtime → Change runtime type → **T4 GPU**.
   - Left sidebar 🔑 **Secrets** → add `ANTHROPIC_API_KEY` → turn on notebook access.
3. **First cell**
   ```python
   !pip install -q -r requirements-train.txt
   import os
   from google.colab import userdata
   os.environ["ANTHROPIC_API_KEY"] = userdata.get("ANTHROPIC_API_KEY")
   ```
4. **Run the training script.** Keep the tab open; Colab can disconnect if idle.

### Repo structure
```
knights-and-knaves/
├── INFO.md            # this file: the plan
├── LOG.md             # what we did, found and decided (source for the video)
├── puzzles.py         # puzzle generator and solver
├── make_data.py       # builds the fixed puzzle sets
├── answers.py         # reads and checks the student's answers
├── data/              # train, dev and test puzzles
├── tests/             # run with: python -m pytest
├── judge.py           # the Claude judge
├── student.py         # Qwen answering puzzles
├── check_judge.py     # compares the judge with the answer key
├── evaluate.py        # marks the pre-test and post-test with the answer key
├── train.py           # RLAIF training with a spending cap
├── progress.py        # shows whether training is working
├── notebook.ipynb     # runs the training and post-test on Colab
└── results/           # (steps 3-6) charts and example outputs
```

### `.gitignore`
```
.env
*.key
grpo-*/
__pycache__/
.pytest_cache/
.DS_Store
.venv/
```

---

## 7. Cost

| Item | Cost |
|---|---|
| Colab T4 GPU | Free (daily usage limits) |
| Qwen model + Python libraries | Free, open source |
| Claude judge (Anthropic API) | Pay-as-you-go; $5 minimum credit. Grading 20 real answers averaged $0.0007 each, so 6,000 calls (1,500 puzzles × 4 answers) would be about $4. Too close to the $5 balance, so the first run should be smaller. |

Fully free alternative: swap the judge for a model with a free API tier (e.g. Gemini via Google AI Studio). Free tiers are rate-limited, so training may slow down or error out.

---

## 8. Plan

| Step | What | Where | Status |
|---|---|---|---|
| 1 | Puzzle generator, answer checker, tests | Laptop | ✅ Done |
| 2 | Build the Claude judge; measure how often it's right and what it costs | Laptop | ✅ Done: matched the key on 60 of 60 answers |
| 3 | Baseline: score the untrained student on the 420 test puzzles (the "before") | Laptop | Done for the 1.5B model (19% on 3-person puzzles); the 3B model needs its own |
| 4 | RLAIF training over several sessions, saving checkpoints | Colab | First stage 1 run stopped: it learned to answer "both knights". Now: switch to the 3B model, teach it with worked solutions written by code (free), then RLAIF. Lessons done: 98% on 3-person practice puzzles. Now: RLAIF on pairs of the original Qwen's own right answers, where Claude scored one's logic higher |
| 5 | Score the checkpoints with both the judge and the answer key | Colab | |
| 6 | Charts, examples, README and video | Laptop | |

**Step 4 starts small:** 2-person puzzles first, then 3-person ones, with about 2,000 judge calls (roughly $1.40) before deciding whether to spend more. The training script has a spending cap: it saves and stops before going over.

**It begins with a 5–10 step trial run** to check memory use, resuming from a checkpoint, and time per step. That tells us how long the full run will take.

**Why 420 test puzzles?** With 60, the margin of error is about ±12 points. With 420 it's about ±5, small enough to trust a real improvement.

---

## 9. Explainer video plan

A nicely edited **conceptual** video: what RLAIF is, and how we used it for Knights & Knaves. Facts, numbers and examples come from [LOG.md](LOG.md).

1. **Hook:** "I trained an AI to solve logic puzzles, using another AI as its only teacher. Did it learn logic, or learn to fool the teacher?"
2. **The puzzle:** explain knights and knaves; solve one on screen.
3. **Where RLAIF fits:** pretraining → instruction tuning → RL. Who gives the score: people, code, or an AI?
4. **Why use an AI judge:** many real tasks have no answer key.
5. **The loop:** the student tries 4 times → the judge scores → GRPO moves it toward the better attempts → repeat.
6. **Our experiment:** hide the answer key during training, then use it to check the result.
7. **Results:** before/after on the same puzzle, and accuracy by difficulty.
8. **The twist:** judge score vs true accuracy, and a case where the judge was wrong.
9. **Why it matters:** what this says about using AI judges where there's no key to check them.

**Save along the way:** charts as PNGs in `results/`, screen recordings of training, and before/after answers to the same puzzle.

---

## 10. One-sentence summary

> I'm training a 3B-parameter LLM on Knights & Knaves logic puzzles using RLAIF, with Claude as the judge and no answer key in training, then using a hidden key to measure how much it really learned to reason.
