import os
from types import SimpleNamespace
from pathlib import Path

_MODEL_DIR = Path(__file__).resolve().parents[1] / "models" / "en-mr-marianmt"

_pipeline = None

def _load_pipeline():
    global _pipeline
    if _pipeline is not None:
        return _pipeline
    if not _MODEL_DIR.exists():
        return None
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

        # Some community models use custom code/configs. Enable trust_remote_code so
        # transformers can load repos with custom model implementations.
        tokenizer = AutoTokenizer.from_pretrained(str(_MODEL_DIR), trust_remote_code=True)
        model = AutoModelForSeq2SeqLM.from_pretrained(str(_MODEL_DIR), trust_remote_code=True)
        _pipeline = pipeline("text2text-generation", model=model, tokenizer=tokenizer, device=-1)
        return _pipeline
    except Exception as e:
        print(f"Failed to load HF model pipeline: {e}")
        return None


class HFTranslator:
    def __init__(self, pipe):
        self.pipe = pipe

    def hypotheses(self, text, num_alternatives=1):
        # Return list of objects with .value attribute to mimic argostranslate
        if self.pipe is None:
            return []
        try:
            gen = self.pipe(text, num_return_sequences=max(1, num_alternatives), do_sample=False)
            if isinstance(gen, dict):
                gen = [gen]
            res = []
            for g in gen[:num_alternatives]:
                value = g.get("generated_text") or g.get("translation_text") or g.get("text")
                if value is None:
                    # Some pipeline versions return the text under different keys
                    value = str(g)
                res.append(SimpleNamespace(value=value))
            return res
        except Exception as e:
            print(f"HFTranslator generation error: {e}")
            return []


def get_translator(src_code, tgt_code):
    # MarianMT supports en->mr and mr->en
    if (src_code.lower(), tgt_code.lower()) in [("en", "mr"), ("mr", "en")]:
        pipe = _load_pipeline()
        if pipe is None:
            return None
        return HFTranslator(pipe)
    return None
