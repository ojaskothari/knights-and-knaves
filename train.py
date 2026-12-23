"""RLAIF training: GRPO with the Claude judge as the teacher. Costs API credit.

    python train.py --output grpo-stage1 --people 2 --steps 250 --budget 1.50

Each step uses 2 puzzles with 4 attempts each, so 8 judge calls. Running the
same command again resumes from the last checkpoint. To continue on harder
puzzles, start a new run from the trained adapter:

    python train.py --output grpo-stage2 --people 2 3 --adapter grpo-stage1/final ...

The answer key is dropped when the puzzles are loaded, so it can't affect training.
"""

import argparse
import json
import os
from pathlib import Path

from answers import parse_answer
from judge import MAX_CALL_COST, judge_many, make_client

PUZZLES = Path("data/train.jsonl")
ATTEMPTS_PER_PUZZLE = 4
PUZZLES_PER_STEP = 2
CALLS_PER_STEP = ATTEMPTS_PER_PUZZLE * PUZZLES_PER_STEP
CLEAR_ANSWER_BONUS = 0.2


def load_puzzles(people):
    """Load training puzzles of these sizes, without their solutions."""
    rows = [json.loads(line) for line in PUZZLES.read_text().splitlines()]
    return [
        {"id": r["id"], "puzzle": r["puzzle"], "names": r["names"], "n_people": r["n_people"]}
        for r in rows if r["n_people"] in people
    ]


class JudgeReward:
    """The reward: Claude's score, plus a small bonus for a clear final answer.

    Every attempt is saved to attempts.jsonl, for the budget and for the video.
    """

    __name__ = "judge_reward"

    def __init__(self, client, log_path):
        self.client = client
        self.log_path = log_path
        lines = log_path.read_text().splitlines() if log_path.exists() else []
        self.spent = sum(json.loads(line)["cost"] for line in lines)  # includes earlier sessions

    def __call__(self, completions, id, puzzle, names, trainer_state, **_):
        texts = [completion[0]["content"] for completion in completions]
        results = judge_many(self.client, list(zip(puzzle, texts)))
        rewards = []
        with self.log_path.open("a") as file:
            for puzzle_id, people, text, result in zip(id, names, texts, results):
                clear = parse_answer(text, people) is not None
                # No score means the call failed. None tells the trainer to skip this
                # attempt; a 0 would teach that the answer was bad.
                reward = None if result.score is None else result.score + CLEAR_ANSWER_BONUS * clear
                rewards.append(reward)
                self.spent += result.cost
                file.write(json.dumps({
                    "step": trainer_state.global_step, "id": puzzle_id, "answer": text,
                    "reward": reward, "score": result.score, "clear_answer": clear,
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

    from student import MAX_NEW_TOKENS, TEMPERATURE, make_messages

    class StopAtBudget(TrainerCallback):
        def on_step_end(self, _args, state, control, **kwargs):
            print(f"step {state.global_step}: ${reward.spent:.3f} of ${args.budget:.2f} spent", flush=True)
            if not can_afford_step(reward.spent, args.budget):
                print("Stopping: another step could go over the budget.")
                control.should_save = control.should_training_stop = True

    gpu = torch.cuda.is_available()
    new_gpu = gpu and torch.cuda.is_bf16_supported(including_emulation=False)  # a T4 is not
    settings = dict(
        output_dir=str(args.output),
        max_steps=args.steps,
        num_generations=ATTEMPTS_PER_PUZZLE,
        # One puzzle at a time, two per update, to fit in a T4's memory.
        per_device_train_batch_size=ATTEMPTS_PER_PUZZLE,
        gradient_accumulation_steps=PUZZLES_PER_STEP,
        max_completion_length=MAX_NEW_TOKENS,
        temperature=TEMPERATURE,
        learning_rate=args.learning_rate,
        warmup_steps=10,
        # Keep score gaps at their real size. Scaling each group would turn tiny,
        # noisy gaps (0.06 vs 0.09) into signals as strong as right vs wrong.
        scale_rewards="none",
        fp16=gpu and not new_gpu,
        bf16=new_gpu,
        save_steps=25,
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
        callbacks=[StopAtBudget()],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True, help="where to save checkpoints")
    parser.add_argument("--people", type=int, nargs="+", default=[2], help="puzzle sizes to train on")
    parser.add_argument("--steps", type=int, required=True)
    parser.add_argument("--budget", type=float, required=True, help="most to spend on this run, in dollars")
    parser.add_argument("--adapter", help="continue from a trained adapter")
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    args = parser.parse_args()

    # A T4 only just fits this. Less wasted GPU memory makes a crash less likely.
    # Must be set before torch loads. Older versions of torch use the second name.
    os.environ.setdefault("PYTORCH_ALLOC_CONF", "expandable_segments:True")
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

    from transformers.trainer_utils import get_last_checkpoint

    from student import load_student

    args.output.mkdir(parents=True, exist_ok=True)
    reward = JudgeReward(make_client(), args.output / "attempts.jsonl")
    if not can_afford_step(reward.spent, args.budget):
        raise SystemExit(f"${reward.spent:.3f} already spent: not enough of ${args.budget:.2f} left for a step.")
    model, tokenizer = load_student()
    model.train()
    trainer = make_trainer(model, tokenizer, load_puzzles(args.people), reward, args)
    trainer.train(resume_from_checkpoint=get_last_checkpoint(str(args.output)))
    trainer.save_model(str(args.output / "final"))
    print(f"Done. Spent ${reward.spent:.3f}. Adapter saved to {args.output / 'final'}")


if __name__ == "__main__":
    main()
