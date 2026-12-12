# Can an AI be trusted as a data analyst in Bangladesh?

30 questions on Bangladesh's economy (2015-2025, World Bank WDI), each in English, Bangla and Banglish.
Correct answers are computed by code. Five questions cannot be answered from the data.

**Status:** results pending; the models have not been run yet.

## Run
1. Upload `kaggle_notebook.ipynb` to Kaggle. Turn on GPU T4 x2 and Internet. Run All.
2. Copy `results.json` from `/kaggle/working/` into `docs/`.
3. GitHub: Settings > Pages > Deploy from branch `main`, folder `/docs`.

## Grading
Correct, wrong, invented (a number when the data has none), refused, or no readable answer.
Numbers match within 0.5% (at least 0.02).

## Limits
30 questions, one country, one table. Each model sees the table in the prompt, so this tests reading
and arithmetic, not memory of statistics. The intervals are wide; do not rank close models.

Data file: `neyamulnehal-code/bangladesh-dollar-engine`, commit d9726f1.
