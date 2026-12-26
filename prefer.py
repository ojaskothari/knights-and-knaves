"""RLAIF: train the student to prefer the answers Claude scored higher (DPO). Free: no API calls.

    python prefer.py results/rlaif/pairs.jsonl --output rlaif-run

Starts from the original Qwen, not the lesson-trained one. Runs on a GPU or an Apple
silicon Mac. Running the same command again resumes from the last checkpoint.
"""

import argparse
import json
from pathlib import Path


def load_pairs(path, puzzles, limit=None):
    """Return the pairs as the chat prompt the student is tested with, plus both replies."""
    from student import make_messages

    pairs = [json.loads(line) for line in Path(path).read_text().splitlines()][:limit]
    return [
        {
            "prompt": make_messages(puzzles[pair["id"]]),
            "chosen": [{"role": "assistant", "content": pair["chosen"]}],
            "rejected": [{"role": "assistant", "content": pair["rejected"]}],
        }
        for pair in pairs
    ]


def make_trainer(model, tokenizer, pairs, output, epochs, learning_rate, **overrides):
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from trl import DPOConfig, DPOTrainer

    gpu = torch.cuda.is_available()
    new_gpu = gpu and torch.cuda.is_bf16_supported(including_emulation=False)  # a T4 is not
    settings = dict(
        output_dir=str(output),
        num_train_epochs=epochs,
        learning_rate=learning_rate,
        lr_scheduler_type="cosine",
        warmup_steps=5,
        beta=0.1,  # how strongly to stay close to the original Qwen
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        gradient_checkpointing=True,
        max_length=1536,  # nothing gets cut off
        fp16=gpu and not new_gpu,
        bf16=new_gpu,
        save_strategy="epoch",
        logging_steps=1,
        report_to="none",
        seed=0,
    )
    settings.update(overrides)
    return DPOTrainer(
        model=model,
        processing_class=tokenizer,
        args=DPOConfig(**settings),
        train_dataset=Dataset.from_list(pairs),
        peft_config=LoraConfig(
            r=16, lora_alpha=32, task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        ),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pairs", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="where to save checkpoints")
    parser.add_argument("--epochs", type=float, default=3)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--limit", type=int, help="use only the first few pairs")
    args = parser.parse_args()

    import torch
    from transformers.trainer_utils import get_last_checkpoint

    from student import load_student

    puzzles = {row["id"]: row for row in map(json.loads, Path("data/train.jsonl").read_text().splitlines())}
    args.output.mkdir(parents=True, exist_ok=True)
    model, tokenizer = load_student()
    if model.device.type == "mps":
        model = model.to(torch.bfloat16)  # float16 without loss scaling can round small updates to zero
    model.train()
    trainer = make_trainer(
        model, tokenizer, load_pairs(args.pairs, puzzles, args.limit), args.output, args.epochs, args.learning_rate,
    )
    trainer.train(resume_from_checkpoint=get_last_checkpoint(str(args.output)))
    trainer.save_model(str(args.output / "final"))
    print(f"Done. Adapter saved to {args.output / 'final'}")


if __name__ == "__main__":
    main()
