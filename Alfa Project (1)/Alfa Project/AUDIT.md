# Project 1 • Alfa Lebanon • Text review

**Decision.** The text pipeline now runs and produces the requested files for 500 rows. Acquisition evidence and team documentation remain open. The PER predictions are unreliable. The original, revised and manually reviewed findings below must stay distinguishable. This is an audit of the text component, not a grade or an assessment of the image and speech tasks.

## Requirements traced to PLDS_Project_Description_.pdf

| Course reference | Finding in the upload | Working copy or remaining evidence |
|---|---|---|
| p. 1, §2, platform and subject | 10 Facebook post links, mostly Arabic discussion of Alfa Lebanon | Meets topic and platform intent. Confirm instructor agreement and public status. |
| pp. 1–2, §2, 500 comments and metadata | 788 export records. Both selected CSV copies lost the identifiers, dates and likes. | data/comments.csv contains 500 rows with date, likes and reversible local aliases. Private ID mapping can be rebuilt from the original CSV. |
| pp. 1–2, Python Apify run | No uploaded script calls apify-client. An export alone cannot establish the acquisition route. | scrape.py is a proposed client, tested only with a simulated response. Retain the original script and actual run evidence or perform an approved Python collection. Console-only downloads are explicitly excluded. |
| p. 2, cleaning | Original 500 had 37 linked comments, including 33 with alfamob. One punctuation-only row and a standalone mention survived. | prepare.py removes links, handles, empty/emoji-only rows and duplicates, applies conservative Arabic normalization and keeps negation and emoji context. |
| p. 2, privacy | Raw export contains names, user IDs, profile links and pictures. Text itself contains salutations. | No raw export, personal author fields, credentials or lookup table in the bundle. Check residual free text before public sharing. Never commit private files. |
| p. 2, Task 1.1, sentiment | The checkpoint is a three-class Arabic BERT classifier. Label order agrees with its configuration. | 500 lowercase labels and finite scores in [0,1]. An explicit model batch size and 128-token cap are used. |
| p. 2, Task 1.1, NER | Correct PERS conversion, offset extraction and counting. Fragmentation and misclassification still occur. | Real batches of eight, 512-token tokenizer limit, first-token aggregation. All three required types present. Each mention is a substring of its source. |
| p. 2, Task 1.1, outputs | No final prediction CSVs were uploaded. Printing value_counts does not produce the required plot. | Generated five-column CSV, 500 parseable entity lists, distribution plot and 10 most frequent predicted spans per type. |
| pp. 5–6, §6, software | Scripts present, no common command to rebuild from source, incomplete OOP, logging and version records. | Python modules, classes, type hints, docstrings, logging, fixed seed, revision IDs, command-line instructions and requirements supplied. Verify on the presentation machine. |
| pp. 1, 5–6, teamwork | Git history and Notion not included. | Every member must commit and explain code. A shared Notion workspace is a condition for grading. |
| p. 6, communication | Report, attribution and presentation not supplied for review. | Add actual text methods, results, errors and contributions to the team report. Acknowledge AI and online assistance in README and report. |

The rubric awards 15% for text. Acquisition (15%), code quality/Git (20%), Notion (10%) and report/presentation (15%) are shared project categories. There is no separate official score for this audit. Translation, a labeled gold set, an LLM client and a model comparison are not mandatory for Task 1.1. Comparing specialized models is one optional bonus route. A bonus is not guaranteed.

## Evidence from all 16 uploads

The two Facebook exports are identical, as are the two cleaned copies and the two final copies. Do not concatenate them. Raw fields contain 788 distinct encoded id values but only 264 distinct commentId strings because spreadsheet-style scientific notation has already removed digits. All 788 decoded comment IDs agree with the corresponding comment or reply URL parameter. Decoding also recovers the 10 source post IDs. Reading the damaged column as a string cannot recover the lost digits.

Five raw records have no text. Keeping the first occurrence of each whitespace-normalized text removes 17 additional records and reproduces all 766 cleaned entries in order. All 500 original final texts match the source, 495 uniquely and five with two candidate records each. The first occurrence is a documented reconstruction, not proof of which identical comment had originally been chosen.

The original 500 can be reproduced exactly by taking 494 comments containing at least one Arabic-block character, followed by the first six remaining comments. That test includes Arabic punctuation. Every selected text is an original string. Four of the six additions have different translations in the 80-row trial. None of those changes reached the final input.

| File or stage | Review |
|---|---|
| translated_comments.csv | All 766 translations match the originals. |
| translated_comments_39.csv | 35 marked translated and 4 needing review. |
| translated_comments_80.csv | 64 marked translated, 12 needing review and 4 pending. |
| translated_comments_80.csv.tmp | 64 marked translated, 13 needing review and 3 pending. This is an intermediate checkpoint. |
| Alfa_comments_analysis (4).csv | 64 marked translated and 16 needing review. Five initial sentiment categories include inquiries and mixed cases. These are not the required three model labels or independently verified truth. |
| main.py | Translation experiment only. Lines 19 and 172 cap selection at 80. Arabic characters alone do not prove a correct translation. Argos is unnecessary for the revised run. |
| check_dataset.py | Checks nulls and exact duplicates. It misses links, punctuation-only items, privacy, field alignment and malformed predictions. |
| merge.py | Lines 16–23 append exactly six original entries and overwrite the same file. This cannot guarantee 500 valid records for a changed dataset. |
| sentiment.py | Line 18 regenerates sequential IDs. Lines 34–41 pass lists but omit inference batch_size. Line 67 replaces existing NER with empty arrays on a rerun. Line 73 prints counts only. |
| ner.py | Uses a sound batch loop and JSON lists. Line 89 forces safetensors although the pinned model revision provides PyTorch weights. Line 421 silently takes the first 500. Case normalization groups capitalization, not Arabic prepositions and aliases. |

## Results of two model runs

The baseline used the uploaded 500 texts and original prediction logic with local weights, fast tokenizer loading via from_slow=False and NER weights loaded from the available PyTorch file. The sentiment tokenizer's default slow-conversion path failed under the tested version because a separate vocab file was absent. The CAMeLBERT pooler warning concerns unused pooling parameters in token classification. The adapted baseline reproduced the video totals exactly. No original prediction CSV was available for row-by-row comparison.

| Measure | Reconstructed baseline | Revised run |
|---|---:|---:|
| Comments | 500 | 500 |
| Alfa account | 146 | 144 |
| Negative / neutral / positive | 167 / 222 / 111 | 167 / 255 / 78 |
| Comments with retained predictions | 189 | 109 |
| PER / LOC / ORG | 92 / 74 / 108 | 15 / 71 / 78 |
| Total mentions | 274 | 164 |
| alfamob as ORG / PER | 22 / 1 | 0 / 0 |

The revised selection retains 487 source records and replaces 13 after normalization, redaction, minimum two-letter filtering and duplicate removal. This is a quality rule chosen for the review. The replacements come from the original export. Of 500 rows, 481 contain Arabic letters and 19 do not. This is a script count, not language detection. The sample prioritizes Arabic and is not random. It spans August 2017 through November 2026, with 314 records in 2026. Posts contribute 15–94 rows each. Avoid generalizing to all Lebanese customers or to current service quality. The changes above combine preprocessing and selection effects. Fewer person mentions are expected when addresses to individual users are removed. A lower entity count does not establish improved accuracy.

## Interpretation for the report

The model predicted 166 negative, 122 neutral and 68 positive comments among 356 other accounts' comments. The 144 Alfa rows contain 1 negative, 133 neutral and 10 positive predictions. Negative share is 46.6% outside the brand account versus 33.4% overall. The largest category changes from neutral to negative. Report both groups. Rows are comments, not unique customers.

The sentiment model assigned negative to C0003 (خدمة صفر دوحة الحص), neutral to C0106 (a cancellation question) and positive to C0021 (thanks). It missed likely criticism in C0662, where the writer asks Alfa to get 4G working before discussing 5G. It labeled the English criticism in C0001 neutral. There are 58 winning scores below 0.50. These are triage candidates, not 58 proven errors. Keep all required labels.

The top lists count predicted surface forms. لبنان and بلبنان are counted separately. Alfa Telecommunications, Alfa, ألفا and الفا can refer to one business. Any alias consolidation belongs in a separately documented table. Preserve unedited baseline predictions. The person table should not be presented as a verified list of real people. Read the separate review of every PER span. C0470 shows a brand predicted as a person at 0.9305, so a fixed 0.90 confidence cutoff would not solve that error. Do not create ten people artificially.

## Before the oral exam

1. Show the real Apify Python call, parameters, dates, record counts, source selection, approval and cost. A mock checks software only.
2. Share Notion with Dr. Hussein Hazimeh. Include members, IDs, platform, roles, tasks with owners and dates, meeting notes, data and model logs, results and repository link. Document late or missing items honestly.
3. Demonstrate Git contributions and the five CSV fields. Explain how each comment maps to the source, why replies matter, why arrays can be empty, and why model confidence differs from accuracy.
4. Include these findings within the team's 8–15 page report. Prepare the 15-minute live presentation followed by five minutes of questions. Every member must present.
5. For a stronger evaluation, independently annotate a sample with agreed guidelines, including negative dialect, positive thanks, questions, brand replies and non-Arabic text. Review missed entities too. No accuracy or recall claim is supported yet.
