"""Optional NEW collection. A live call may cost money. Never run on import."""
import argparse
import logging
import os
from pathlib import Path
import pandas as pd
from apify_client import ApifyClient
from dotenv import load_dotenv


class Scraper:
    """Collect public comments from authorized Facebook post URLs."""
    actor = 'apify/facebook-comments-scraper'

    def collect(self, urls: list[str], limit: int, client: ApifyClient) -> None:
        """Save private source records and a separate run receipt."""
        if not urls or limit<1:
            raise ValueError('Provide URLs and a positive limit')
        settings = {'startUrls':[{'url':u} for u in urls],
                    'resultsLimit':limit,'includeNestedComments':True}
        run = client.actor(self.actor).call(run_input=settings)
        if not run or run['status']!='SUCCEEDED':
            raise RuntimeError('Check the Apify run status')
        rows = list(client.dataset(run['defaultDatasetId']).iterate_items())
        if not rows:
            raise ValueError('No comments collected')
        root = Path('private')/run['id']
        root.mkdir(parents=True,exist_ok=False)
        pd.json_normalize(rows,sep='/').to_csv(root/'raw.csv',index=False,encoding='utf-8-sig')
        receipt = {key:run.get(key) for key in ['id','startedAt','finishedAt','usageTotalUsd','defaultDatasetId']}
        receipt.update(actor=self.actor,records=len(rows),limit=limit,posts=len(urls))
        pd.DataFrame([receipt]).to_csv(root/'receipt.csv',index=False)
        logging.info('Collected %d records in %s',len(rows),root)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    parser=argparse.ArgumentParser()
    parser.add_argument('--live',action='store_true',required=True,help='Launch a potentially billable actor')
    parser.add_argument('--limit',type=int,required=True,help='Actor resultsLimit setting')
    args=parser.parse_args()
    load_dotenv()
    links = Path('posts.txt').read_text(encoding='utf8').splitlines()
    Scraper().collect([x.strip() for x in links if x.strip()],args.limit,ApifyClient(os.environ['APIFY_TOKEN']))
