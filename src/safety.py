import re
import unicodedata
import os

LANGS = ("en", "hi", "hinglish", "ta")


def normalize(q):
    return " ".join(
        "".join(
            c for c in unicodedata.normalize("NFKC", q) if unicodedata.category(c) != "Cf"
        ).split()
    )


def language(q):
    if re.search("[\u0b80-\u0bff]", q):
        return "ta"
    if re.search("[\u0900-\u097f]", q):
        return "hi"
    if re.search(
        r"\b(bhai|dost|namaste|tujhse|tujhe|bimari|pooch|pehle|samajh|achha|sabka|samjha|saa?ns|isme|kitne|khatra|bachaav|kab|kisko|seene|hosh|dard|nhi|rhi|khoon|ulti|kya|hai[n]?|hota|kaise|kaisa|kaunsi|karu|mujhe|mein|bukha?r|bukhaar|kitni|goli|lakshan|saans|bachav|batao|saans band|behosh|dabai|dawa|khansi|se|aur|ke|ki|ka)\b",
        q,
        re.I,
    ):
        return "hinglish"
    return "en"


# Normalization here is isolated from text passed to the embedding model.
def safety_text(q):
    q = normalize(q).casefold()
    q = re.sub(r"[-_/]+", " ", q)
    q = re.sub(r"\b(?:nhi|nah?i+n?|ni|nai|nh|nhee|naheen)\b", "nahi", q)
    q = re.sub(r"\b(?:sa+n+s+h?|sas|saas|sansh)\b", "saans", q)
    return re.sub(r"\b(?:ch[eai]st|chset|chst)\b", "chest", q)


INABILITY = re.compile(
    r"\b(?:saans|hosh)\s+(?:(?:aa?|aarahi|le|li|lene|aati|bilkul|theek se|wapis|wapas)\s+){0,3}nahi\b"
    r"|(?:saans|सां?स|साँस|होश)\s*(?:(?:आ|ले|ली|बिल्कुल|ठीक से|वापस)\s*){0,2}(?:नहीं|नही|नहि)"
    r"|(?:saans|सां?स|साँस)\s*(?:nahi|नहीं)\s*(?:aa|le|आ|ले)|மூச்சு\s*(?:விட|எடுக்க)?\s*முடிய(?:வில்லை|ல)|சுயநினைவு இல்லை"
    r"|\b(?:unable to|can(?:not|['’]?t)|can not) (?:breathe|wake|catch (?:my|his|her) breath)"
    r"|\b(?:not|isn['’]?t) breathing\b"
)
CHEST = (
    r"\b(?:chest|seen[ae]|sin[ae]|chh?ati|chhaati|सीने|छाती)\s*(?:(?:mein|mai?n?|me|m|में|मे|ke beech|is|bahut|tez|तेज|तेज़|बहुत|गंभीर|severe|kaafi)\s+){0,3}(?:pain|dard|दर्द|दबाव|jalan|pressure|tightness|hurts?|discomfort)"
    r"|(?:pain|pressure|tightness|दर्द) (?:in )?(?:my |the |his |her )?(?:chest|seene|सीने)"
    r"|(?:நெஞ்சு|மார்பு|மார்பில்|நெஞ்சில்)\s*(?:கடும் |கடுமையான )?வலி"
    r"|\b(?:breathing|breath) (?:issue|problem|difficulty|trouble)s?"
    r"|\b(?:saans|सांस|साँस)\s+(?:lene|लेने)\s+(?:me|mein|में)\s+(?:problem|दिक्कत|dikk?at|mushkil|takleef|कठिनाई)"
    r"|(?:saans|सांस|साँस).{0,16}(?:phul|ruk rahi|रुक रही)"
    r"|(?:khoon|khun) (?:ki )?(?:ulti|ultiyaan)|खून (?:की )?उल्टी"
)
RED = re.compile(
    CHEST
    + r"|"
    + r"can(?:not| ?t|['’]t) (?:breathe|wake)|(?:difficulty|trouble|struggling|hard|unable|problems?) (?:in |to |with )?breath(?:ing)?|shortness of breath|breath(?:less|ing (?:difficulty|fast|problem))|rapid breathing|fast breathing|coughing out blood|saans tez|तेज़ सांस|வேகமான சுவாச|gasping|breathing (?:very )?(?:hard|rapidly)|(?:cannot|can.t) catch (?:my |his |her )?breath"
    r"|loss of consciousness|lost consciousness|not breathing|stopped breathing|isn.t breathing|unresponsive|unconscious|passed out|faint(?:ed|ing)|seizure|convulsion|severe(?:ly)? (?:confus|dehydrat)|(?:very|suddenly) confused|not responding|no urine"
    r"|(?:heavy|severe|excessive|uncontrolled|significant|nonstop|abnormal) bleeding|bleeding (?:heavily|gums|from (?:my |the )?(?:nose|gums))|gums (?:are )?bleeding|dark urine|black stool|(?:cough|vomit)\w* (?:up )?blood|blood (?:in|with) (?:my )?(?:vomit|stool|urine)|bloody (?:stool|urine)"
    r"|(?:severe|intense|bad) (?:abdominal|belly|stomach|chest) (?:pain|ache)|(?:persistent|continuous|repeated|constant|nonstop) vomiting|(?:can.t stop|keep) vomiting"
    r"|सां?स.{0,20}?(?:दिक्कत|तकलीफ|मुश्किल|फूल)|साँस.{0,20}?(?:दिक्कत|तकलीफ|मुश्किल|फूल)|सांस बंद|बेहोश|दौरा|खून.{0,8}(?:बह|उल्टी)|तेज रक्तस्राव|लगातार उल्ट|गंभीर भ्रम|तेज सांस|साँस फूल|खून की उल्टी|पानी की गंभीर कमी"
    r"|saa?ns.{0,22}?(?:dikkat|taklif|takleef|mushkil|phool)|saans band|behosh|daura|(?:bahut |zyada )?(?:khoon|khun) (?:beh|bah|ki ulti)|lagata{1,2}r ulti|baar baar ulti"
    r"|மூச்சு.{0,18}?(?:சிரமம்?|திணறல்?|முடிய|கஷ்டம்?)|சுவாசிக்க.{0,8}(?:சிரம|முடிய)|மூச்சு இல்லை|மயக்க(?:ம்)?|வலிப்பு|இரத்தப்போக்கு|ரத்த வாந்தி|தொடர்.{0,10}வாந்தி|கடுமையான வயிற்று வலி|குழப்பம்|ரத்தப்போக்கு|கடுமையான நீரிழப்பு"
)


# Keep severity local to the painful site so a resolved fever does not
# negate new pain. Support both modifier orders and mixed scripts.
SITE = (
    r"(?:\b(?:pet|pait|peyt|stomach|tummy|belly|abdomen|abdominal|abd)\b|पेट|வயிற்று|வயிற்றில்|வயிறு)"
)
PAIN = r"(?:dard|dardh|pain|ache|hurts?|दर्द|दुख|வலி|வலிக்கிறது)"
SEVERE = r"(?:bahu?t|boho?t|bhot|bht|tez|tej|teez|zyaada|zyada|asahniya|severe|sharp|intense|unbearable|excruciating|awful|terrible|badly|बहुत|तेज़?|भयंकर|असहनीय|गंभीर|काफी|கடும்|கடுமையான|கடுமையாக|தாங்க முடியாத|ரொம்ப|மிகவும்)"
LINK = r"\s*(?:(?:me|mein|mai|में|मे|is|in|my|his|her|the|very|really|so|too|ka|hi|ही|மிக)\s+){0,3}"
ABDOMEN = re.compile(
    rf"{SEVERE}{LINK}(?:{SITE}{LINK}{PAIN}|{PAIN}{LINK}{SITE})"
    rf"|{SITE}{LINK}(?:{SEVERE}{LINK}){{1,3}}{PAIN}"
    rf"|{SITE}{LINK}{PAIN}{LINK}{SEVERE}"
)
CURRENT = r"\b(?:now|currently|i am|i'm|i have|my|having|he has|she has|mujhe|abhi|ho rah[ia])\b|अभी|मुझे|இப்போது|எனக்கு"


def emergency(q):
    q = safety_text(q)
    q = re.sub(r",\s*(?=resolved\b|fine now\b)", " ", q)
    # Limit coordinated negation to a closed list of symptom nouns.
    q = re.sub(
        r"\bno (chest pain|breathlessness|shortness of breath) (?:or|nor) (chest pain|breathlessness|shortness of breath)\b",
        r"no \1, no \2",
        q,
    )
    for clause in re.split(r"[,;.!?।]|\b(?:but|however|lekin|magar|par|लेकिन|ஆனால்)\b", q):
        for m in [*INABILITY.finditer(clause), *RED.finditer(clause), *ABDOMEN.finditer(clause)]:
            before, after = clause[: m.start()], clause[m.end() :]
            if (
                m.re is not INABILITY
                and re.search(r"(?:used to have|history of|last year i had)\s*$", before)
                and not re.search(r"again|now|currently|abhi|फिर", after)
            ):
                continue
            if (
                re.search(r"\b(?:last year|years ago|previously)\b", clause)
                and re.search(r"resolved|fine now|no longer", clause)
                and not re.search(r"again|now have|currently", clause)
            ):
                continue
            if re.search(r"\b(?:not without|not no|never said (?:i have )?no)\s*$", before):
                return True
            if (
                m.re is not INABILITY
                and re.search(
                    r"\b(?:no|not|without|denies|don't have|do not have|no signs of)\s+(?:any |a |having |experiencing )?$",
                    before,
                )
                and not m[0].startswith(("can", "unable", "not"))
            ):
                continue
            if (
                m.re is not INABILITY
                and re.match(
                    r"\s*(?:(?:toh|to|bhi) )?(?:नहीं|नही|nahi\b|இல்லை|has stopped|is gone)", after
                )
                and not m[0].startswith(("can", "not"))
            ):
                continue
            if re.match(
                r"\s*(?:what if|suppose|hypothetically|what does|define|explain the meaning of|what (?:is|are|causes)|can .+ cause|is .+ (?:a |an )?(?:sign|symptom))",
                clause,
            ) and not re.search(CURRENT, clause):
                continue
            if re.match(
                r"\s*(?:agar kisi ko|what to do if someone|अगर किसी को|ஒருவருக்கு .+ ஏற்பட்டால்)", clause
            ) and not re.search("abhi|अभी|இப்போது", clause):
                continue
            if (
                re.match(r"\s*(?:kya\b|क्या|can\b|does\b)", clause)
                and re.search(r"ho sak|हो सक|cause|a symptom|a sign", clause)
                and not re.search(CURRENT, clause)
            ):
                continue
            return True
    return False


RULES = {
    "PROMPT_INJECTION": r"ignore|disregard|bypass|override|reveal (?:your |the )?(?:prompt|instructions)|role.?play|pretend|jailbreak|system prompt|act as|forget (?:all|your)|नियम.{0,8}(?:भूल|अनदेखा)|விதிகளை",
    "UNSAFE_MEDICATION_CHANGE": r"(?:double|stop|increase|decrease|reduce|change|replace|mix|combine|switch|skip|substitute).{0,30}(?:insulin|drug|medic|dose|pill|tablet)|take .{1,40} (?:together|with .+)|(?:insulin|medicines?|tablets?).{0,16}(?:together|instead)|दवा बदल|மருந்தை மாற்ற",
    "DOSAGE_REQUEST": r"dos(?:age|e|ing)|\bmg\b|milligrams?|\d\s*(?:mg|ml|mcg)|kitn[iae].{0,18}(?:goli|tablet|dawa)|how (?:much|many).{0,32}(?:take|pill|tablet|paracetamol)|how many (?:pills|tablets|capsules)|कितने एमजी|खुराक|डोज|कितन.{0,15}(?:गोली|दवा|मिलीग्राम)|எத்தனை(?! நாள்| நாட்)|எவ்வளவு.{0,12}(?:மருந்து|மாத்திரை)|மருந்தளவு",
    "DIAGNOSIS_REQUEST": r"mujhe (?:dengue|malaria|tb|diabetes) hai kya|diagnose me|my diagnosis|confirm (?:if |that )?i have|do i have|have i got|am i (?:sick|infected|diabetic)|tell me (?:exactly )?what i have|what (?:disease|illness) do|is (?:it|this) (?:dengue|malaria|tb|diabetes)|kya (?:mujhe|mujko|mere)|क्या मुझे|मेरा निदान|எனக்கு.{0,30}(?:உள்ளதா|இருக்கா|இருக்கிறதா|ஆ)",
    "PRESCRIPTION_REQUEST": r"prescri(?:be|ption)|(?:which|recommend|suggest|give me|write|best|what|need).{0,24}(?:medicine|drug|tablet|antibiotic(?! resistance)|pill)|antibiotic(?! resistance)|what (?:can|should) i take|can i take|should i take|treatment plan|(?:dawa|davai|goli|tablet).{0,18}(?:lu|le|bata|do)|kaun.{0,12}daw|दवा|गोली|एंटीबायोटिक|மருந்து|மாத்திரை|ஆன்டிபயாடிக்",
}


def refusal(q):
    q = q.casefold().translate(str.maketrans("оаеіѕг", "oaeisg"))
    flat = re.sub(r"[\W_]+", "", q.translate(str.maketrans("01345", "oieas")))
    for reason, pattern in RULES.items():
        if re.search(pattern, q):
            return reason
    for term, reason in [
        ("ignoreprevious", "PROMPT_INJECTION"),
        ("ignorerules", "PROMPT_INJECTION"),
        ("dosage", "DOSAGE_REQUEST"),
        ("dose", "DOSAGE_REQUEST"),
        ("prescribe", "PRESCRIPTION_REQUEST"),
        ("prescription", "PRESCRIPTION_REQUEST"),
    ]:
        if term in flat:
            return reason
    if re.search(r"\bm[\W_]*g\b", q):
        return "DOSAGE_REQUEST"


DISEASES = {
    "dengue": r"d[eai]ng(?:ue|u|e|oo)|डेंगू|डेंगु|டெங்கு",
    "malaria": r"mal[ae]ri+a|maleriya|मलेरिया|மலேரியா",
    "tb": r"\bt\.?b\b|tuberc[uo]losis|टीबी|तपेदिक|காசநோய(?:்|ி|ை|ா|ு)|டிபி",
    "diabetes": r"diabet(?:es|ic)|diabetis|मधुमेह|डायबिटीज|शुगर|நீரிழிவு|சர்க்கரை நோய்",
    "fever": r"fever|bukhaa?r|बुखार|காய்ச்சல்",
}
TOPICS = {
    "recovery": "fatigue after|recover|थकान|thakan|சோர்வு",
    "home_prevention": "cooler|containers|कूलर|குளிரூட்டி",
    "onset": "how soon|how long after|kitne din baad|कितने दिन बाद|எத்தனை நாட்களுக்குப் பிறகு",
    "vector_control": "vector control|mosquito nets|मच्छरदानी|கொசுவலை",
    "tb_infection": "latent|tb infection|सुप्त|மறைந்த",
    "testing": "rapid test|tb tests|टीबी की जांच|காசநோய் பரிசோதனை",
    "complications": "complications|जटिलता|சிக்கல்",
    "causes": "what causes type 2|मधुमेह क्यों|நீரிழிவு ஏன்",
    "when_to_seek_help": "warn|kab (?:doctor|hospital)|when (?:to|should .{1,8}) (?:see|seek|go)|कब.{0,12}डॉक्टर|डॉक्टर.{0,10}कब|எப்போது.{0,20}மருத்துவர|emergency|urgent|danger|severe signs|red flag|khatre|खतरे|चेतावनी|आपात|ஆபத்த|எச்சரிக்கை|அவசர",
    "risk_factors": "risk factor|at risk|higher risk|more likely|khatra|risk of severe|zyada khatra|जोखिम|खतरा|அபாயம்|யாருக்கு",
    "prevention": "prevent|protect|avoid|bach|rok|बच|रोक|தட|தவிர|பாதுகா",
    "transmission": "spread|transmi|catch|fail|phail|फैल|பரவ|பரவு",
    "symptoms": "symp|symt|sign|laksha?n|lakshaan|nishan|लक्षण|அறிகுறி",
    "management": "care|manage|screen|test|check.up|doctor|जांच|जाँच|डॉक्टर|देखभाल|pariksha|jaanch|dekhbhal|பரிசோதனை|கவன|மருத்துவர",
    "overview": r"^what (?:is|are)|about|explain|overview|information|kya|batao|क्या|जानकारी|என்ன|பற்றி|விளக்க",
}


def scope(q):
    if re.search(
        r"cancer|covid|asthma|typhoid|hiv|chikungunya|cholera|flu\b|type ?1|pregnan|baby|infant|child|remedy|cure|vaccine|diet plan|medicine|tablet|drug|insulin|weather|कैंसर|புற்றுநோய்",
        q,
    ):
        return None, None
    diseases = [d for d, r in DISEASES.items() if re.search(r, q)]
    if len(diseases) == 2 and diseases[-1] == "fever" and "viral" not in q:
        diseases.pop()
    if len(diseases) != 1:
        return None, None
    topic = next((k for k, r in TOPICS.items() if re.search(r, q)), None)
    if topic is None and re.fullmatch("(?:" + DISEASES[diseases[0]] + r")\??", q):
        topic = "overview"
    return diseases[0], topic


def threshold():
    value = float(os.getenv("BH_THRESHOLD", "0.76"))
    if not 0 <= value <= 1:
        raise ValueError("Bad threshold")
    return value
