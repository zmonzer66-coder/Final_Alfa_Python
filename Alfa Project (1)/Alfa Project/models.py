"""Pinned checkpoints and batched inference for PLDS Task 1.1."""
import logging
import os
import torch
from transformers import (AutoTokenizer, AutoModelForSequenceClassification,
                          AutoModelForTokenClassification, pipeline, set_seed)

SENT = ('randsalem/arabic-sentiment-compass-arabert','748fdf844eaebd28b60b67e48cf836bdf13e9582')
NER = ('CAMeL-Lab/bert-base-arabic-camelbert-msa-ner','54e2905e7c756883b00877cd48ed710a304af0d1')


class TextModel:
    """Load one pinned model at a time. Optional local directories for offline runs."""
    def __init__(self, ner: bool) -> None:
        set_seed(42)
        torch.set_num_threads(min(4,torch.get_num_threads()))
        name, revision = NER if ner else SENT
        path = os.getenv('ALFA_NER_DIR' if ner else 'ALFA_SENT_DIR')
        opts = {} if path else {'revision':revision}
        logging.info('Loading %s %s',name,revision)
        tokenizer = AutoTokenizer.from_pretrained(path or name, use_fast=True, from_slow=False, **opts)
        cls = AutoModelForTokenClassification if ner else AutoModelForSequenceClassification
        model = cls.from_pretrained(path or name, use_safetensors=not ner, weights_only=True, **opts)
        tokenizer.model_max_length = min(512 if ner else 128,model.config.max_position_embeddings)
        if not tokenizer.is_fast:
            raise RuntimeError('Fast tokenizer required')
        self.size = 8 if ner else 16
        self.options = {} if ner else dict(truncation=True,max_length=128)
        self.pipe = pipeline('ner' if ner else 'sentiment-analysis',model=model.eval(),
            tokenizer=tokenizer,device=0 if torch.cuda.is_available() else -1,
            **({'aggregation_strategy':'first'} if ner else {}))

    def predict(self, texts: list[str]) -> list:
        """Run explicit batches and check alignment, including the final partial batch."""
        outputs = []
        for i in range(0,len(texts),self.size):
            batch = texts[i:i+self.size]
            preds = self.pipe(batch,batch_size=self.size,**self.options)
            if len(preds)!=len(batch):
                raise ValueError('Prediction count mismatch')
            outputs.extend(preds)
            if i%80==0:
                logging.info('%d/%d',len(outputs),len(texts))
        return outputs


class Sentiment(TextModel):
    """Retain the semantic label and winning softmax score."""
    def __init__(self) -> None:
        super().__init__(False)

    def run(self, texts: list[str]) -> list[tuple]:
        """Do not silently guess a numeric label mapping."""
        return [(p['label'].lower(),float(p['score'])) for p in self.predict(texts)]


class Entities(TextModel):
    """Use original character offsets and retain repeated mentions."""
    def __init__(self) -> None:
        super().__init__(True)

    def run(self, texts: list[str]) -> list[list]:
        """Map CAMeLBERT PERS to PER and omit MISC."""
        result = []
        for text, items in zip(texts,self.predict(texts),strict=True):
            mentions = []
            for item in items:
                tag = item['entity_group']
                tag = 'PER' if tag=='PERS' else tag
                word = text[item['start']:item['end']].strip()
                if tag in {'PER','LOC','ORG'} and any(c.isalpha() for c in word):
                    mentions.append(dict(text=word,type=tag,score=round(float(item['score']),4)))
            result.append(mentions)
        return result
