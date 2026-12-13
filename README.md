# Can an AI be trusted as a data analyst in Bangladesh?

A benchmark that asks language models about Bangladesh's economy in English, Bangla and Banglish,
checks every answer against values computed by code, and then tests whether fine-tuning helps.

**[Try the live site](https://neyamulnehal-code.github.io/ai-analyst-bangladesh/)**: see the scores,
get a new random question, and grade any chatbot's reply.

## Results

### Fine-tuning Qwen2.5-7B on other countries' data
![Share of correct answers before and after fine-tuning, by language and question type](docs/finetune_before_after.png)

Qwen2.5-7B (4-bit, LoRA r=16, 2 epochs) was trained on 2000 questions built from India, Pakistan, Nepal,
Indonesia and Sri Lanka. On the Bangladesh set, never used in training, correct answers rose from 58/90 to 76/90.

- Bangla rose from 13/30 to 25/30: 15 answers gained, 3 lost (exact McNemar p = 0.008).
  The English change (25 to 27) is within chance.
- In 12 of the 13 remaining wrong answers the numbers and formula were right and the arithmetic was not.
- One new refusal: the model said the table stops at 2024, apparently copying the Sri Lanka examples,
  whose table ends that year.

### Two small models as they come (16-bit)

| Correct out of 30 | English | Bangla | Banglish |
|---|---|---|---|
| Qwen2.5-7B | 20 | 13 | 20 |
| Phi-3.5-mini | 16 | 3 | 8 |

| Correct across three languages | Qwen2.5-7B | Phi-3.5-mini |
|---|---|---|
| Look up one value | 18/18 | 15/18 |
| Calculate (change, average, ratio) | 18/42 | 5/42 |
| Find the highest or lowest year | 3/15 | 3/15 |
| Say "not available" on unanswerable questions | 15/15 | 10/15 |

The second table also counts a right answer written without the `ANSWER:` prefix.
The five Banglish percentage questions were reworded and rerun: the first wording, "(komle negative)",
had led Qwen to answer "not available" in four replies.

## Method
- **Data:** World Bank World Development Indicators, 2015-2025, from
  [bangladesh-dollar-engine](https://github.com/neyamulnehal-code/bangladesh-dollar-engine) at commit d9726f1.
- **Questions:** 30, each in three languages: look up, difference, percentage change, highest or lowest year,
  average, ratio, and five that the table cannot answer. Each prompt contains the full table.
- **Grading:** correct, wrong, invented (a number when the data has none), refused, or no readable answer.
  Numbers match within 0.5% (at least 0.02). The same rules run in `core.py` and `docs/grade.js`.

## Limits
- 30 questions, one country's table. The three language versions of a question are not independent.
- Training and test share question wording, so the fine-tuning result shows transfer to unseen figures,
  not to new kinds of question.
- The 4-bit model scored 25/30 in English before training against 20/30 for the 16-bit run, so setup
  alone moves scores. Compare each table only within itself.
- Small arithmetic errors inside the 0.5% tolerance count as correct.

## Reproduce
| File | What it does |
|---|---|
| `notebooks/1_benchmark.ipynb` | Runs both models on the 30 questions (Kaggle, GPU T4 x2, Internet on) |
| `notebooks/2_rerun_banglish_pct.ipynb` | Reruns the ten reworded replies |
| `notebooks/3_finetune.ipynb` | Fine-tunes Qwen and scores it |
| `tests/check_results.py` | Re-grades all published replies; no GPU or packages needed |

`1_benchmark.ipynb` now uses the reworded Banglish questions, so a fresh run includes them.
All replies are in `docs/graded_answers.csv` and `docs/finetune_answers.csv`.
