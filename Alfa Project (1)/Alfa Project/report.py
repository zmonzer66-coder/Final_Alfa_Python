"""Validate the five-column result, then derive all figures and tables."""
import json
import logging
from pathlib import Path
from collections import Counter
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from prepare import norm, URL


class Report:
    """Check correspondence and count mentions, including repeated mentions."""
    def run(self, source: pd.DataFrame, path: Path) -> None:
        """Fail on broken identifiers, invalid scores or malformed entity lists."""
        d = pd.read_csv(path, dtype=str, keep_default_na=False)
        labels = ['negative','neutral','positive']
        if list(d)!=['comment_id','text','sentiment','sentiment_score','entities']:
            raise ValueError('Wrong output schema')
        if not d[['comment_id','text']].equals(source[['comment_id','text']]):
            raise ValueError('Source ID or text mismatch')
        if not d.sentiment.isin(labels).all() or not d.sentiment_score.astype(float).between(0,1).all():
            raise ValueError('Invalid sentiment or score')
        if d.text.str.contains(URL).any() or d.text.str.strip().eq('').any():
            raise ValueError('Residual links or blank text')
        counts = {tag:Counter() for tag in ['PER','LOC','ORG']}
        rows = []
        for record in d.itertuples():
            items = json.loads(record.entities)
            if not isinstance(items,list):
                raise ValueError('Expected JSON list')
            for item in items:
                tag,word,score = item['type'],item['text'],item['score']
                if not word or word not in record.text or not 0<=score<=1 or tag not in counts:
                    raise ValueError(record.comment_id)
                counts[tag][norm(word).casefold()] += 1
                rows.append([record.comment_id,word,tag,score])
        top = [[tag,i,name,n] for tag,c in counts.items()
               for i,(name,n) in enumerate(c.most_common(10),1)]
        def save(data: list, cols: str, file: str) -> None:
            """Write Excel-compatible tables even if there are no detections."""
            pd.DataFrame(data,columns=cols.split()).to_csv(path.parent/file,index=False,encoding='utf-8-sig')
        save(top,'entity_type rank entity count','top_entities.csv')
        save(rows,'comment_id entity entity_type confidence','all_entities.csv')
        table = pd.crosstab(source.source_group,d.sentiment).reindex(
            index=['Other','Alfa'], columns=labels, fill_value=0)
        table.loc['All'] = table.sum()
        table.to_csv(path.parent/'sentiment_counts.csv')
        logging.info('Validated %d rows and %d mentions\n%s',len(d),len(rows),table)
        fig,ax = plt.subplots(figsize=(10,4.7))
        fig.subplots_adjust(left=.23,right=.96,top=.75,bottom=.22)
        fig.text(.04,.90,'Alfa Lebanon  |  Facebook sentiment',weight='bold',size=18,color='#183048')
        fig.text(.04,.81,'Model predictions by author group  •  500 comments across 10 posts',size=11,color='#425767')
        names=['All comments','Other accounts','Alfa account']
        for y,group in enumerate(['All','Other','Alfa']):
            total = table.loc[group].sum()
            left=0
            for key,color in zip(labels,['#ac3d39','#536a82','#087764']):
                n = table.loc[group,key]
                w = 100*n/total
                ax.barh(y,w,left=left,height=.63,color=color,label=key.title() if y==0 else None)
                if w>=10:
                    ax.text(left+w/2,y,f'{n}  ({w:.1f}%)',ha='center',va='center',color='white',weight='bold')
                left+=w
            names[y] += f'  ({total})'
        ax.set_yticks(range(3),names)
        ax.invert_yaxis()
        ax.set_xlim(0,100)
        ax.set_xticks([])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
        ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.05),frameon=False)
        fig.text(.04,.04,'Segments below 10% are unlabelled. Exact counts appear in sentiment_counts.csv.',size=9)
        fig.savefig(path.parent/'sentiment_distribution.png',dpi=180)
        plt.close(fig)
