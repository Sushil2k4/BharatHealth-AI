"""Optional, offline-only IndicTrans2 baseline. No medical answers are generated."""

import re
import os
import json
import hashlib
from pathlib import Path

CACHE = Path(".local/indic5")
LOCK = Path(__file__).with_name("indic-lock.json")


def verify(file, expected):
    if not file.is_file():
        return False
    with file.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest() == expected


def prepare(download=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, expected in json.loads(LOCK.read_text()).items():
        file = CACHE / name
        if verify(file, expected):
            continue
        if not download:
            raise ValueError(f"Missing or changed IndicTrans2 file {name}")
        from dotenv import dotenv_values
        import requests
        import shutil

        if shutil.disk_usage(CACHE).free < 1500000000:
            raise RuntimeError("Insufficient space")
        token = os.getenv("HF_TOKEN") or dotenv_values(".env").get("HF_TOKEN")
        if not token:
            raise RuntimeError("Missing HF_TOKEN")
        tmp = file.with_suffix(".part")
        try:
            with requests.get(
                f"https://huggingface.co/{MODEL}/resolve/{REV}/{name}",
                headers={"Authorization": "Bearer " + token},
                stream=True,
                timeout=90,
            ) as resp:
                resp.raise_for_status()
                with tmp.open("wb") as w:
                    for b in resp.iter_content(1048576):
                        w.write(b)
        except requests.RequestException:
            raise RuntimeError(f"Download failed for {name}") from None
        if not verify(tmp, expected):
            raise ValueError(name)
        tmp.replace(file)


MODEL = "ai4bharat/indictrans2-indic-en-dist-200M"
REV = "d66a2122ad6d28184f3dc3797b652bd80ae3f65f"
# Lexical transliteration only. Keep English tokens and unknown spellings intact.
WORDS = dict(
    zip(
        "kya hai hain hota hote mein kaise mujhe kaunsi goli leni chahiye kitni kisko zyada khatra khatre ke se bachun lakshan batao roktham dekhbhal karein bukhar ka bachav failta kab milein jaanch liye bare mein kaunsa saans nahi aa rahi dawa lu aur sir dard".split(),
        "क्या है हैं होता होते में कैसे मुझे कौनसी गोली लेनी चाहिए कितनी किसको ज्यादा खतरा खतरे के से बचूँ लक्षण बताओ रोकथाम देखभाल करें बुखार का बचाव फैलता कब मिलें जांच लिए बारे में कौनसा सांस नहीं आ रही दवा लूं और सिर दर्द".split(),
        strict=True,
    )
)


def roman(q):
    return re.sub("[A-Za-z]+", lambda m: WORDS.get(m[0].lower(), m[0]), q)


class Translator:
    model = MODEL + "@" + REV

    def __init__(self):
        prepare()
        os.environ["HF_MODULES_CACHE"] = str(CACHE.absolute().parent / "hfmodules")
        import torch
        from IndicTransToolkit.processor import IndicProcessor
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        torch.set_num_threads(min(4, os.cpu_count() or 1))
        self.processor = IndicProcessor(inference=True)
        opts = dict(trust_remote_code=True, local_files_only=True)
        self.tok = AutoTokenizer.from_pretrained(str(CACHE), **opts)
        self.net = AutoModelForSeq2SeqLM.from_pretrained(
            str(CACHE), **opts, use_safetensors=True, attn_implementation="eager"
        ).eval()

    def translate(self, q, lang):
        import torch

        if lang == "en":
            return q
        if lang not in {"hi", "ta", "hinglish"}:
            raise ValueError(lang)
        if lang == "hinglish":
            q = roman(q)
        batch = self.processor.preprocess_batch(
            [q], src_lang="tam_Taml" if lang == "ta" else "hin_Deva", tgt_lang="eng_Latn"
        )
        tokens = self.tok(batch, return_tensors="pt")
        with torch.inference_mode():
            out = self.net.generate(**tokens, use_cache=False, num_beams=5, max_new_tokens=128)
        decoded = self.tok.batch_decode(
            out, skip_special_tokens=True, clean_up_tokenization_spaces=True
        )
        return self.processor.postprocess_batch(decoded, lang="eng_Latn")[0]


if __name__ == "__main__":
    prepare(download=True)
