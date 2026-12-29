"""Rebuild 500 pseudonymized comments from the private Alfa Facebook export."""
import argparse
import base64
import logging
import re
import unicodedata
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import pandas as pd

URL = re.compile(r'(?i)https?://\S+|www\.\S+|\b(?:alfamob\.co|alfa\.com\.lb|mbc222\.com)\b\S*')
BRAND = 'Alfa Telecommunications'


def norm(text: str) -> str:
    """Preserve dialect, hamza, negation, numbers and emojis."""
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r'[ـ\u064b-\u0652\u200b-\u200f\u202a-\u202e\ufeff]', '', text)
    return ' '.join(text.split())


class Cleaner:
    """Resolve source identifiers, mask author names and select valid unique rows."""

    def clean(self, row: dict, names: re.Pattern) -> str:
        """Remove links, handles and personal salutations before either model."""
        text = norm(URL.sub(' ', row['text']))
        text = re.sub(r'(?<!\w)@[\w.]+', ' ', text)
        text = re.sub(r'\b[\w.+-]+@[\w.-]+\.[a-zA-Z]+', ' ', text)
        if row['profileName'] == BRAND:
            text = re.sub(r'^Hello [^,]{1,24},','Hello,', text)
            text = re.sub(r'^مرحبا[، .]+[a-zA-Z]+[ .]+','مرحبا، ',text)
            text = re.sub(r'\^.{0,12}$','',text)
            text = re.sub(r'^(يؤسفنا سماع ذلك) [^،.]{1,25}(?=[،.])',r'\1',text)
            text = re.sub(r'^((?:أهلا|اهلا|مرحبا|مرحباً|صباح الخير|مساء الخير))\s+[^،,:!؟.]{1,35}(?=[،,:!؟.])',r'\1',text)
        for key in ['parentReply/author/name','parentComment/author/name']:
            name = norm(row.get(key,''))
            if name and name != BRAND:
                text = re.sub(r'^'+re.escape(name)+r'(?!\w)', '', text, flags=re.I)
        text = names.sub(' ',text)
        return norm(text.replace("@"," ")).strip(' ،,:')

    def build(self, path: str) -> None:
        """Use first source occurrence on duplicates. Keep private ID crosswalk local."""
        raw = pd.read_csv(path, dtype=str, keep_default_na=False)
        names = {norm(n) for n in raw.profileName if n != BRAND and len(norm(n).split())>=2}
        pattern = re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(names,key=lambda n:(-len(n),n))))+r')(?!\w)',re.I)
        raw['key'] = raw.text.str.split().str.join(' ')
        raw = raw[raw.key.ne('')].drop_duplicates('key')
        raw = raw.sort_values('key',key=lambda s: ~s.str.contains('[\u0600-\u06ff]'),kind='stable')
        out, private, seen = [], [], set()
        # Manual privacy review for this fixed export only, using record positions.
        import hashlib
        fixed = hashlib.sha256(Path(path).read_bytes()).hexdigest() == '0e8e6789de231ef3518a5fbde0d46fb04f8d0d0f3e4c9ecdafbdb2c9f74661de'
        for idx,r in raw.iterrows():
            text = self.clean(r.to_dict(),pattern)
            if fixed:
                num = idx+1
                if num in {726,748,780,781}:  # only a personal name
                    continue
                skip = {505:2,607:5,695:2}.get(num,0)
                text = ' '.join(text.split()[skip:])
                if num in {128,344}:
                    parts = text.split()
                    parts[2 if num==128 else 3] = 'مستخدم'
                    text = ' '.join(parts)
            if sum(c.isalpha() for c in text)<2 or text.casefold() in seen:
                continue
            post, cid = base64.b64decode(r.id).decode().removeprefix('comment:').split('_')
            query = parse_qs(urlparse(r.commentUrl).query)
            if cid not in query.get('reply_comment_id',query.get('comment_id',[])):
                raise ValueError(f'ID mismatch at source record {idx+1}')
            seen.add(text.casefold())
            # Stable, non-personal aliases within this fixed export.
            alias = f'C{idx+1:04d}'
            post_alias = f'P{sorted(raw.facebookUrl.unique()).index(r.facebookUrl)+1:02d}'
            out.append(dict(comment_id=alias,post_id=post_alias,date=r.date,likes=r.likesCount,
                            source_group='Alfa' if r.profileName==BRAND else 'Other',text=text))
            private.append(dict(comment_id=alias,source_comment_id=cid,source_post_id=post))
            if len(out)==500:
                break
        if len(out)!=500 or len({i['source_comment_id'] for i in private})!=500:
            raise ValueError('Need 500 distinct valid source records')
        for folder in ('data','private'):
            Path(folder).mkdir(exist_ok=True)
        pd.DataFrame(private).to_csv('private/id_map.csv',index=False)
        pd.DataFrame(out).to_csv('data/comments.csv',index=False,encoding='utf-8-sig')
        logging.info('Prepared %d rows',len(out))


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser()
    parser.add_argument('export')
    Cleaner().build(parser.parse_args().export)
