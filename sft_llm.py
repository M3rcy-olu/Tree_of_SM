# Standard SFT Flow with Model Abstraction for LLaMA 3 70B

import os
import json
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset, DatasetDict
from sklearn.model_selection import train_test_split
from evaluate import load as load_metric
from torch.utils.tensorboard import SummaryWriter

# ========== Configurations ==========
class Config:
    base_model = "meta-llama/Meta-Llama-3-70B-Instruct"
    model_type = "causal-lm"
    use_lora = True
    lora_config = LoraConfig(
        r=8, lora_alpha=32, target_modules=["q_proj", "v_proj"], lora_dropout=0.05, bias="none", task_type="CAUSAL_LM"
    )
    max_seq_length = 2048
    output_dir = "./sft_llama3"
    logging_dir = "./logs"
    num_train_epochs = 3
    per_device_train_batch_size = 4
    gradient_accumulation_steps = 4
    learning_rate = 2e-5
    fp16 = True
    save_steps = 500
    eval_steps = 500
    eval_strategy = "steps"
    json_path = "./data/scientific_examples.json"
    val_split = 0.1
    test_split = 0.1

config = Config()

# ========== Tokenizer ==========
tokenizer = AutoTokenizer.from_pretrained(config.base_model)
tokenizer.pad_token = tokenizer.eos_token

# ========== Load JSON Dataset and Split ==========
def load_split_dataset():
    with open(config.json_path, 'r') as f:
        data = json.load(f)

    train_val, test = train_test_split(data, test_size=config.test_split, random_state=42)
    train, val = train_test_split(train_val, test_size=config.val_split / (1 - config.test_split), random_state=42)

    dataset = DatasetDict({
        "train": Dataset.from_list(train),
        "validation": Dataset.from_list(val),
        "test": Dataset.from_list(test)
    })
    return dataset

# ========== Tokenization ==========
def tokenize(example):
    prompt = f"<|user|> {example['input']}\n<|assistant|> {example['output']}"
    tokenized = tokenizer(
        prompt,
        padding="max_length",
        max_length=config.max_seq_length,
        truncation=True,
        return_tensors="pt"
    )
    tokenized["labels"] = tokenized["input_ids"].clone()
    return tokenized

raw_datasets = load_split_dataset()
tokenized_datasets = raw_datasets.map(tokenize, remove_columns=raw_datasets["train"].column_names)

# ========== Model & PEFT Abstraction ==========
def load_model():
    model = AutoModelForCausalLM.from_pretrained(
        config.base_model,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True
    )
    if config.use_lora:
        model = prepare_model_for_kbit_training(model)
        model = get_peft_model(model, config.lora_config)
    return model

model = load_model()

# ========== Semantic Evaluation with Logging ==========
bertscore = load_metric("bertscore")
tb_writer = SummaryWriter(log_dir=config.logging_dir)
eval_step_counter = 0

def compute_metrics(eval_preds):
    global eval_step_counter
    preds, labels = eval_preds
    decoded_preds = tokenizer.batch_decode(preds, skip_special_tokens=True)
    decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)

    results = bertscore.compute(predictions=decoded_preds, references=decoded_labels, lang="en")

    precision = sum(results["precision"]) / len(results["precision"])
    recall = sum(results["recall"]) / len(results["recall"])
    f1 = sum(results["f1"]) / len(results["f1"])

    tb_writer.add_scalar("eval/bertscore_precision", precision, eval_step_counter)
    tb_writer.add_scalar("eval/bertscore_recall", recall, eval_step_counter)
    tb_writer.add_scalar("eval/bertscore_f1", f1, eval_step_counter)
    eval_step_counter += 1

    return {
        "bertscore_precision": precision,
        "bertscore_recall": recall,
        "bertscore_f1": f1
    }

# ========== Trainer Setup ==========
training_args = TrainingArguments(
    output_dir=config.output_dir,
    logging_dir=config.logging_dir,
    per_device_train_batch_size=config.per_device_train_batch_size,
    gradient_accumulation_steps=config.gradient_accumulation_steps,
    num_train_epochs=config.num_train_epochs,
    learning_rate=config.learning_rate,
    save_steps=config.save_steps,
    evaluation_strategy=config.eval_strategy,
    eval_steps=config.eval_steps,
    fp16=config.fp16,
    logging_steps=50,
    save_total_limit=2,
    report_to=["tensorboard"],  # TensorBoard visualization
    push_to_hub=False
)

data_collator = DataCollatorForLanguageModeling(tokenizer, mlm=False)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["validation"],
    data_collator=data_collator,
    compute_metrics=compute_metrics
)

# ========== Train ==========
trainer.train()

# ========== Save ==========
model.save_pretrained(config.output_dir)
tokenizer.save_pretrained(config.output_dir)

# ========== Evaluate on Test Set ==========
test_metrics = trainer.evaluate(tokenized_datasets["test"])
print("Test Set Evaluation:", test_metrics)

tb_writer.close()
