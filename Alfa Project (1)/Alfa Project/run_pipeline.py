"""Run Task 1.1 from the selected 500 rows. Rebuild summaries with --report-only."""
import argparse
import logging
import json
from pathlib import Path
import pandas as pd


def main() -> None:
    """Save results only after both passes succeed."""
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser()
    parser.add_argument('--report-only', action='store_true')
    args = parser.parse_args()
    df = pd.read_csv('data/comments.csv',dtype=str,keep_default_na=False)
    if len(df)!=500 or df.comment_id.nunique()!=500 or df.text.nunique()!=500:
        raise ValueError('Expected 500 unique rows')
    path = Path('outputs/text_results.csv')
    path.parent.mkdir(exist_ok=True)
    if not args.report_only:
        from models import Sentiment, Entities
        texts = df.text.tolist()
        pred = Sentiment().run(texts)
        entities = Entities().run(texts)
        out = df[['comment_id','text']].copy()
        out['sentiment'],out['sentiment_score'] = zip(*pred)
        out['entities'] = [json.dumps(e,ensure_ascii=False) for e in entities]
        tmp = path.with_suffix('.tmp')
        out.to_csv(tmp,index=False,encoding='utf-8-sig')
        tmp.replace(path)
    from report import Report
    Report().run(df,path)


if __name__ == '__main__':
    main()
