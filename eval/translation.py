"""Optional, offline-only IndicTrans2 baseline. No medical answers are generated."""

import re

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
        from IndicTransToolkit import IndicProcessor
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.processor = IndicProcessor(inference=True)
        self.tok = AutoTokenizer.from_pretrained(MODEL, revision=REV, trust_remote_code=True)
        self.net = AutoModelForSeq2SeqLM.from_pretrained(
            MODEL, revision=REV, trust_remote_code=True
        ).eval()

    def translate(self, q, lang):
        import torch

        if lang == "en":
            return q
        if lang == "hinglish":
            q = roman(q)
        batch = self.processor.preprocess_batch(
            [q], src_lang="tam_Taml" if lang == "ta" else "hin_Deva", tgt_lang="eng_Latn"
        )
        tokens = self.tok(batch, return_tensors="pt")
        with torch.inference_mode():
            out = self.net.generate(**tokens, num_beams=5, max_new_tokens=128)
        decoded = self.tok.batch_decode(
            out, skip_special_tokens=True, clean_up_tokenization_spaces=True
        )
        return self.processor.postprocess_batch(decoded, lang="eng_Latn")[0]
