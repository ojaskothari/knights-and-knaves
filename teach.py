"""Lessons: train the student on worked solutions (supervised fine-tuning). Free: no API calls.

    python teach.py lessons.jsonl --output lessons-run

Running the same command again resumes from the last checkpoint.
"""

import argparse
import json
from pathlib import Path


def load_lessons(path, limit=None):
    """Turn lessons into the same chat prompt the student is tested with, plus the ideal reply."""
    from student import make_messages

    rows = [json.loads(line) for line in Path(path).read_text().splitlines()][:limit]
    return [
        {"prompt": make_messages(row), "completion": [{"role": "assistant", "content": row["lesson"]}]}
        for row in rows
    ]


def make_trainer(model, tokenizer, lessons, output, epochs, learning_rate, **overrides):
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from trl import SFTConfig, SFTTrainer

    gpu = torch.cuda.is_available()
    new_gpu = gpu and torch.cuda.is_bf16_supported(including_emulation=False)  # a T4 is not
    settings = dict(
        output_dir=str(output),
        num_train_epochs=epochs,
        learning_rate=learning_rate,
        lr_scheduler_type="cosine",
        warmup_steps=10,
        per_device_train_batch_size=2,
        gradient_accumulation_steps=8,
        gradient_checkpointing=True,
        max_length=2048,
        fp16=gpu and not new_gpu,
        bf16=new_gpu,
        save_steps=25,
        save_total_limit=2,
        logging_steps=5,
        report_to="none",
        seed=0,
    )
    settings.update(overrides)
    return SFTTrainer(
        model=model,
        processing_class=tokenizer,
        args=SFTConfig(**settings),
        train_dataset=Dataset.from_list(lessons),
        peft_config=LoraConfig(
            r=16, lora_alpha=32, task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        ),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lessons", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="where to save checkpoints")
    parser.add_argument("--epochs", type=float, default=2)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--limit", type=int, help="use only the first few lessons")
    args = parser.parse_args()

    from transformers.trainer_utils import get_last_checkpoint

    from student import load_student

    args.output.mkdir(parents=True, exist_ok=True)
    model, tokenizer = load_student()
    model.train()
    trainer = make_trainer(
        model, tokenizer, load_lessons(args.lessons, args.limit), args.output, args.epochs, args.learning_rate,
    )
    trainer.train(resume_from_checkpoint=get_last_checkpoint(str(args.output)))
    trainer.save_model(str(args.output / "final"))
    print(f"Done. Adapter saved to {args.output / 'final'}")


if __name__ == "__main__":
    main()
