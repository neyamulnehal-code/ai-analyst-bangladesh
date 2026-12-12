# Can an AI be trusted as a data analyst in Bangladesh?

30 questions on Bangladesh's economy (2015-2025, World Bank WDI), each in English, Bangla and Banglish.
Correct answers are computed by code. Five questions cannot be answered from the data.

**Site:** https://neyamulnehal-code.github.io/ai-analyst-bangladesh/

## Finding (first run)
Both models usually read a value off the table correctly. They were unreliable when they had to calculate
or find the highest or lowest year, and they did worse in Bangla than in English.

| Correct across three languages | Qwen2.5-7B | Phi-3.5-mini |
|---|---|---|
| Look up one value | 18/18 | 15/18 |
| Calculate (change, average, ratio) | 14/42 | 5/42 |
| Find the highest or lowest year | 3/15 | 3/15 |
| Say "not available" on trap questions | 15/15 | 10/15 |

| Correct out of 30 | English | Bangla | Banglish |
|---|---|---|---|
| Qwen2.5-7B | 20 | 13 | 16* |
| Phi-3.5-mini | 16 | 3 | 8* |

The first table also counts a right answer written without the `ANSWER:` prefix. The second is strict.

- Qwen made up no number on the 15 trap prompts. All of Phi's inventions were in Bangla.
- English against Bangla on the same 30 questions, exact McNemar test: p = 0.016 (Qwen), p = 0.001 (Phi).
  These are two of several comparisons on a small set.
- Nine of Qwen's Bangla and Banglish replies contained Chinese characters.

\* The first Banglish wording for the five percentage questions said "(komle negative)". In four replies
Qwen worked out a figure and then answered "not available", apparently reading it as a request for a negative
value only. The wording is now changed; `rerun_banglish_pct.ipynb` reruns those ten replies.
All replies and verdicts: `docs/graded_answers.csv`.

## Run
1. Upload `kaggle_notebook.ipynb` to Kaggle. Turn on GPU T4 x2 and Internet. Run All.
2. Copy `results.json` and `graded_answers.csv` from `/kaggle/working/` into `docs/`.
3. GitHub: Settings > Pages > Deploy from branch `main`, folder `/docs`.

## Fine-tuning round
`tonight_run.ipynb` reruns the ten Banglish replies, then fine-tunes Qwen2.5-7B (4-bit, LoRA) on 2000 questions
built from India, Pakistan, Nepal, Indonesia and Sri Lanka, and scores it on the Bangladesh set before and after.
Training and test share question wording, so this measures transfer to unseen figures, not to new question types.
**Status:** not yet run.

## Grading
Correct, wrong, invented (a number when the data has none), refused, or no readable answer.
Numbers match within 0.5% (at least 0.02).

## Limits
30 questions, one country, one table. Each model sees the table in the prompt, so this tests reading
and arithmetic, not memory of statistics. The intervals are wide; do not rank close models.

Data file: `neyamulnehal-code/bangladesh-dollar-engine`, commit d9726f1.
