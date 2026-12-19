# StateShift | Which edits should an assistant keep?

A customer asks to move an order to express shipping. In one conversation the change is approved. In another it is pending. Can a small model return the right record in **both** cases while leaving unrelated fields alone?

[Model repository](https://huggingface.co/amankr2615/StateShift-v2) · [Source](https://github.com/amankr2615/StateShift)

## Experiment

Each synthetic English prompt contains three records and a sequence of edits. The answer is a flat JSON record, or a single clarification field when the target is explicitly ambiguous. Each pair changes one instruction line and has two distinct correct answers.

| Stage | Data | Purpose |
|---|---:|---|
| Adaptive Data | 6,000 | Separate preparation run with checklist verification |
| Visualize | 5,000 accessible | Explore structure and check inferred operation counts |
| AutoScientist | 1,200 supplied | 600 intact pairs from the original pool, uploaded through raw processing without augmentation |
| Development | 288 | Inspect failures before final evaluation |
| Evaluation | 960 | 480 pairs, evenly split across standard cases, alternate phrasing, longer logs and unseen domains |

The AutoScientist input comes from the original pool. The separate adaptation output was not used for this run. The four training domains are meetings, trips, orders and tickets. Projects and parcels are held out. Approval, scope, rollback, ambiguity, conditional updates and copying each contribute 200 training examples.

## AutoScientist training results

AutoScientist reported a **91% win rate for the adapted Qwen3.5-2B model** and **9% for the base model**. Exact JSON accuracy on the separate 960-example benchmark remains unverified.

| AutoScientist comparison | Training and validation loss |
|---|---|
| ![Base 9%, adapted 91%](win-rates.png) | ![Training and validation losses decline over 48 steps](train-eval-loss.png) |
| **Learning rate** | **Gradient norm** |
| ![Learning rate rises then decays](train-eval-learning-rate.png) | ![Gradient norm drops from about 7 to below 1](train-eval-gradient-norm.png) |

Run `d0430206` used LoRA rank 16 and alpha 32 for two epochs. At step 48, the logged training loss was 0.01796 and validation loss was 0.02399. The last two charts retain the dashboard's generic Train/Loss legend. Their titles identify the plotted metrics.

## Reproduce the data checks

Run in this directory with Python 3.11. The generator recreates the full synthetic pool and evaluation splits. The verifier compares the included training subset with the first 600 pair IDs in that pool.

```bash
python build.py
python verify.py
python check.py
```

## Evaluation

The starting recipe uses Qwen/Qwen3.5-2B, LoRA rank 16, alpha 32, two epochs and a learning rate of 0.00005. See starting_recipe.json. AutoScientist may change the configuration during optimization. Check the final run record before attributing results to a specific recipe.

**Control results** on the synthetic evaluation split

| Method | Exact JSON | Both members correct |
|---|---:|---:|
| Last literal mentioned per record and field | 246/960 | 59/480 |
| Parser with full knowledge of generator templates | 960/960 | 480/480 |

These controls measure the benchmark. Base and tuned language model results have not been verified here. AutoScientist win rate should be reported separately from exact JSON accuracy.

For compatible full chat checkpoints, install torch, transformers and accelerate. Replace TUNED_PATH with a local merged checkpoint or compatible repository. Adapter-only exports need their matching base and PEFT. Check the exported model format before running. The runner uses greedy decoding and a 96-token cap. Send only the prompt to the model.

```bash
python run.py Qwen/Qwen3.5-2B test base.txt
python run.py TUNED_PATH test tuned.txt
python score.py test base.txt tuned.txt
```

Alternatively supply one raw single-line response per row in test.jsonl order. Open StateShift_Audit.html locally for 12 additional matched pairs and manual comparison.

## Limitations

The synthetic grammar can be solved by a specialized parser. Clarification cues repeat and may encourage keyword matching. A shared generator limits claims about real conversations. The extra audit is AI-authored. Evaluation prompts are public and should be excluded from training. The model does not operate a live account. AI assistance supported data generation, evaluation code and documentation.
