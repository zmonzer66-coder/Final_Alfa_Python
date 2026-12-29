# Alfa Lebanon | Project 1, text component

This is a reviewed working copy for a team to verify and explain. Read AUDIT.md before submission. The CSVs and plot are real outputs. Neither a fresh Apify run nor human annotation is implied.

## Reproduce the text stage

Unzip, open a terminal in the folder containing run_pipeline.py and use Python 3.12. The course permits 3.10+, but this tested dependency set targets 3.12. On Windows PowerShell use the following commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_pipeline.py --report-only
.\.venv\Scripts\python.exe run_pipeline.py
```

On Linux or macOS use python3.12 -m venv .venv and replace the Windows executable path with .venv/bin/python. Close CSV files in Excel first. The report-only command checks the included results and recreates summaries without model inference. The full command runs both models and writes the outputs. The first full run downloads roughly 1 GB of weights from Hugging Face in addition to the Python packages. No API key is needed for either model. Use a separate directory for experiments. CPU inference was tested on Python 3.12 with Torch 2.8.0+cpu, using local checkpoint copies. Minor numerical differences are possible across hardware.

- data/comments.csv contains 500 selected texts, pseudonymous comment and post keys, source date, likes and a group flag. C-numbers refer to one-based source records. P-numbers index the sorted input links. They are local aliases, not Facebook IDs.
- models.py records both model revisions and sets seed 42. Sentiment uses 16 per batch, right truncation at 128 tokens. NER uses 8 per batch, the fast tokenizer, first-token word aggregation and the token classifier's truncation at 512 tokens. Raw text is retained in the output even when model input is truncated. The model's winning score is not a measure of accuracy.
- outputs/text_results.csv is the five-column deliverable. Parse entities with json.loads. The empty list means no retained entity. outputs/all_entities.csv uses the same keys. outputs/top_entities.csv counts occurrences, not distinct comments. Case and diacritics are normalized, but spellings and attached prepositions remain separate. No hand correction is applied to predicted labels.
- outputs/sentiment_counts.csv and sentiment_distribution.png include all rows and two disjoint author groups. Other accounts are not necessarily customers. Compare neutral rates before drawing conclusions about satisfaction.

## Rebuild the dataset privately

Keep the original export outside the repository. To regenerate from the supplied 788-row export, run the command below in a fresh copy. The input must be the unedited CSV, including original line endings.

```powershell
.\.venv\Scripts\python.exe prepare.py "PATH_TO_PRIVATE_EXPORT.csv"
```

This saves the exact comment and post IDs in private/id_map.csv. Do not publish this file. The script decodes the source id and checks the comment component against commentUrl. It assumes this export format. Do not use rounded spreadsheet IDs. The source-specific privacy corrections are enabled only for the verified file digest. Rerun the models after preparing a new sample. The URL and address rules are conservative heuristics. Privately check residual names and personal details before sharing. Text and dates can still be searchable. If the instructor requests original IDs, supply the mapping privately under the course data rules.

## Acquisition evidence

scrape.py is an additional Python client for a possible new collection. It was tested with a mock only. It cannot certify how the uploaded export was obtained. If the original run was made with Python, retain that script and run evidence. Otherwise use the instructor-approved public posts and a real Python run. Review posts.txt, permissions, actor pricing and resultsLimit first. A live call can incur costs and produce different rows. Copy .env.example to .env locally and enter your token. Example only, after reviewing the budget:

```powershell
.\.venv\Scripts\python.exe scrape.py --live --limit 100
```

The proposed actor is apify/facebook-comments-scraper. Each run stores a new private folder. Check the returned schema, counts and anonymization manually. If fewer than 500 usable rows remain, collect more approved data. Do not combine counts from different runs. Record the actor, parameters, run ID, dates, number of rows and actual cost in Notion.

## Sources and disclosure

- https://huggingface.co/randsalem/arabic-sentiment-compass-arabert
- https://huggingface.co/CAMeL-Lab/bert-base-arabic-camelbert-msa-ner
- https://apify.com/apify/facebook-comments-scraper/input-schema
- https://apify.com/apify/facebook-comments-scraper/api/python

OpenAI ChatGPT assisted with review, code development, cleaning, testing and interpretation. The team must verify the outputs, describe its actual contributions and include an accurate disclosure in the report too. This text component alone is not the full course submission.
