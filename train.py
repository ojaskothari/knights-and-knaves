"""RLAIF training: GRPO with the Claude judge as the teacher. Costs API credit.

    python train.py --output grpo-stage1 --people 2 --steps 75 --budget 0.85

Each step uses 4 puzzles with 4 attempts each, so 16 judge calls. Running the
same command again resumes from the last checkpoint. To continue on harder
puzzles, start a new run from the trained adapter:

    python train.py --output grpo-stage2 --people 2 3 --adapter grpo-stage1/final ...

For 4-person puzzles, starting from the lesson-trained Qwen:

    python train.py --output rlaif4-trial --puzzles data/train_4.jsonl --people 4 \\
        --adapter lessons-final --steps 5 --budget 0.20

Add --pause-at 25 to stop after step 25 for a check. The same command without it
(or with a later step) continues to --steps.

The answer key is dropped when the puzzles are loaded, so it can't affect training.
"""

import argparse
import json
import os
from collections import Counter
from pathlib import Path

from answers import parse_answer
from judge import MAX_CALL_COST, judge_many, make_client

PUZZLES = Path("data/train.jsonl")
ATTEMPTS_PER_PUZZLE = 4
PUZZLES_PER_STEP = 4
CALLS_PER_STEP = ATTEMPTS_PER_PUZZLE * PUZZLES_PER_STEP
CLEAR_ANSWER_BONUS = 0.2
# Stop if this share of recent answers is the same, such as "both knights" every
# time. The first stage 1 run fell into that shortcut. Untrained Qwen's favorite is 42%.
SHORTCUT_SHARE = 0.7
SHORTCUT_WINDOW = 5 * CALLS_PER_STEP


def load_puzzles(people, path=PUZZLES):
    """Load training puzzles of these sizes, without their solutions."""
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    return [
        {"id": r["id"], "puzzle": r["puzzle"], "names": r["names"], "n_people": r["n_people"]}
        for r in rows if r["n_people"] in people
    ]


def answer_pattern(text, names):
    """The roles in the order people are named, such as "knight/knave", or None if unclear."""
    roles = parse_answer(text, names)
    return "/".join(roles[name] for name in names) if roles else None


def favorite_answer(patterns):
    """The most common answer and its share of all attempts. Needs no answer key."""
    counts = Counter(p for p in patterns if p)
    if not counts:
        return None, 0.0
    pattern, count = counts.most_common(1)[0]
    return pattern, count / len(patterns)


def found_shortcut(patterns):
    """Is the student giving nearly the same answer to every recent puzzle?"""
    recent = patterns[-SHORTCUT_WINDOW:]
    return len(recent) == SHORTCUT_WINDOW and favorite_answer(recent)[1] >= SHORTCUT_SHARE


class JudgeReward:
    """The reward: Claude's score, plus a small bonus for a clear final answer.

    Every attempt is saved to attempts.jsonl, for the budget and for the video.
    """

    __name__ = "judge_reward"

    def __init__(self, client, log_path):
        self.client = client
        self.log_path = log_path
        lines = log_path.read_text().splitlines() if log_path.exists() else []
        rows = [json.loads(line) for line in lines]  # includes earlier sessions
        self.spent = sum(row["cost"] for row in rows)
        self.patterns = [row["pattern"] for row in rows]

    def __call__(self, completions, id, puzzle, names, trainer_state, **_):
        texts = [completion[0]["content"] for completion in completions]
        results = judge_many(self.client, list(zip(puzzle, texts)))
        rewards = []
        with self.log_path.open("a") as file:
            for puzzle_id, people, text, result in zip(id, names, texts, results):
                pattern = answer_pattern(text, people)
                clear = pattern is not None
                # No score means the call failed. None tells the trainer to skip this
                # attempt; a 0 would teach that the answer was bad.
                reward = None if result.score is None else result.score + CLEAR_ANSWER_BONUS * clear
                rewards.append(reward)
                self.spent += result.cost
                self.patterns.append(pattern)
                file.write(json.dumps({
                    "step": trainer_state.global_step, "id": puzzle_id, "answer": text,
                    "reward": reward, "score": result.score, "clear_answer": clear, "pattern": pattern,
                    "verdict": result.verdict.model_dump() if result.verdict else None,
                    "error": result.error, "cost": result.cost,
                }) + "\n")
        if all(result.score is None for result in results):
            raise RuntimeError(f"Every judge call failed ({results[0].error}). Run again to resume.")
        return rewards


def can_afford_step(spent, budget):
    """Is there room for another step even if every call costs the maximum?"""
    return spent + CALLS_PER_STEP * MAX_CALL_COST <= budget


def make_trainer(model, tokenizer, rows, reward, args, **overrides):
    """Set up GRPO. Libraries are imported here so the tests above need no GPU."""
    import torch
    from datasets import Dataset
    from peft import LoraConfig, PeftModel
    from transformers import TrainerCallback
    from trl import GRPOConfig, GRPOTrainer

    from student import MAX_NEW_TOKENS, make_messages

    class StopEarly(TrainerCallback):
        def on_step_end(self, _args, state, control, **kwargs):
            print(f"step {state.global_step}: ${reward.spent:.3f} of ${args.budget:.2f} spent", flush=True)
            if not can_afford_step(reward.spent, args.budget):
                print("Stopping: another step could go over the budget.")
                control.should_save = control.should_training_stop = True
            if state.global_step == args.pause_at:
                print(f"Pausing after step {state.global_step}, as asked.")
                control.should_save = control.should_training_stop = True
            if found_shortcut(reward.patterns):
                favorite, share = favorite_answer(reward.patterns[-SHORTCUT_WINDOW:])
                print(f"Stopping: {share:.0%} of recent answers were {favorite}. That's a shortcut, not logic.")
                control.should_save = control.should_training_stop = True

    gpu = torch.cuda.is_available()
    new_gpu = gpu and torch.cuda.is_bf16_supported(including_emulation=False)  # a T4 is not
    settings = dict(
        output_dir=str(args.output),
        max_steps=args.steps,
        num_generations=ATTEMPTS_PER_PUZZLE,
        # All 16 attempts are written and judged together, but learned from one at a
        # time: 4-person answers are long, and a T4 has little memory to spare.
        per_device_train_batch_size=1,
        gradient_accumulation_steps=CALLS_PER_STEP,
        max_completion_length=MAX_NEW_TOKENS,
        temperature=args.temperature,
        learning_rate=args.learning_rate,
        warmup_steps=10,
        # Keep score gaps at their real size. Scaling each group would turn tiny,
        # noisy gaps (0.06 vs 0.09) into signals as strong as right vs wrong.
        scale_rewards="none",
        fp16=gpu and not new_gpu,
        bf16=new_gpu,
        save_steps=5,  # a crash can only waste the credit for 5 steps
        save_total_limit=3,
        logging_steps=1,
        report_to="none",
        seed=0,
    )
    settings.update(overrides)
    lora = LoraConfig(
        r=16, lora_alpha=32, task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter, is_trainable=True)
    return GRPOTrainer(
        model=model,
        processing_class=tokenizer,
        reward_funcs=reward,
        args=GRPOConfig(**settings),
        train_dataset=Dataset.from_list([{"prompt": make_messages(r), **r} for r in rows]),
        peft_config=None if args.adapter else lora,
        callbacks=[StopEarly()],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True, help="where to save checkpoints")
    parser.add_argument("--puzzles", type=Path, default=PUZZLES, help="the puzzle file to train on")
    parser.add_argument("--people", type=int, nargs="+", default=[2], help="puzzle sizes to train on")
    parser.add_argument("--steps", type=int, required=True)
    parser.add_argument("--budget", type=float, required=True, help="most to spend on this run, in dollars")
    parser.add_argument("--adapter", help="continue from a trained adapter")
    parser.add_argument("--learning-rate", type=float, default=3e-5)
    parser.add_argument("--temperature", type=float, default=0.7, help="higher makes attempts differ more")
    parser.add_argument("--pause-at", type=int, help="stop after this step; run again to continue")
    args = parser.parse_args()

    puzzles = load_puzzles(args.people, args.puzzles)
    if not puzzles:
        raise SystemExit(f"No puzzles with {args.people} people in {args.puzzles}.")
    if args.adapter and not (Path(args.adapter) / "adapter_config.json").exists():
        raise SystemExit(f"No adapter_config.json in {args.adapter}.")

    # A T4 only just fits this. Less wasted GPU memory makes a crash less likely.
    # Must be set before torch loads. Older versions of torch use the second name.
    os.environ.setdefault("PYTORCH_ALLOC_CONF", "expandable_segments:True")
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

    from transformers.trainer_utils import get_last_checkpoint

    from student import load_student

    args.output.mkdir(parents=True, exist_ok=True)
    checkpoint = get_last_checkpoint(str(args.output))
    done = int(checkpoint.rsplit("-", 1)[1]) if checkpoint else 0
    if done >= (args.pause_at or args.steps):
        raise SystemExit(f"Already trained to step {done}. Nothing to do.")
    reward = JudgeReward(make_client(), args.output / "attempts.jsonl")
    if not can_afford_step(reward.spent, args.budget):
        raise SystemExit(f"${reward.spent:.3f} already spent: not enough of ${args.budget:.2f} left for a step.")
    model, tokenizer = load_student()
    model.train()
    trainer = make_trainer(model, tokenizer, puzzles, reward, args)
    trainer.train(resume_from_checkpoint=checkpoint)
    if trainer.state.global_step == args.pause_at and args.pause_at < args.steps:
        print(f"Paused at step {args.pause_at} of {args.steps}. Spent ${reward.spent:.3f}.")
        return
    trainer.save_model(str(args.output / "final"))
    print(f"Done. Spent ${reward.spent:.3f}. Adapter saved to {args.output / 'final'}")


if __name__ == "__main__":
    main()
