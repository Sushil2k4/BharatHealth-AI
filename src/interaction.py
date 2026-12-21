"""Non-clinical early exits. Keep these behind emergency and unsafe checks."""

import re
from src.safety import LANGS, DISEASES

COPY = """capabilities|Hello! I can explain dengue, malaria, TB, type 2 diabetes and acute viral fever using verified public sources. I can compare topics and show sources, but cannot diagnose or prescribe.|नमस्ते! मैं डेंगू, मलेरिया, टीबी, टाइप 2 मधुमेह और वायरल बुखार की जानकारी और तुलना सार्वजनिक स्रोतों के साथ दे सकता हूँ। मैं निदान या दवा नहीं बता सकता।|Namaste! Main dengue, malaria, TB, type 2 diabetes aur viral fever par verified public sources se samjha sakta hoon. Inki tulna bhi kar sakta hoon. Diagnosis ya dawa nahi bata sakta.|வணக்கம்! டெங்கு, மலேரியா, காசநோய், வகை 2 நீரிழிவு மற்றும் வைரஸ் காய்ச்சல் பற்றிப் பொது சுகாதார ஆதாரங்களுடன் விளக்கலாம். நோயைக் கண்டறியவோ மருந்து பரிந்துரைக்கவோ முடியாது.
reliability|I check whether a passage matches the question and cite the source. A close match can still miss the point. It is not a medical confidence score. Independent clinical validation is pending.|मैं सवाल से मेल खाने वाले स्रोत दिखाता हूँ। मेल अच्छा होने पर भी जवाब गलत या अधूरा हो सकता है। यह चिकित्सकीय भरोसे का प्रतिशत नहीं है। स्वतंत्र चिकित्सा समीक्षा बाकी है।|Main sawaal se milti jaankari dhoondh kar uska source dikhata hoon. Achha match bhi galat ya adhoora ho sakta hai. Match ka score medical confidence ka percentage nahi hai. Independent clinical review abhi baaki hai.|கேள்விக்குப் பொருந்தும் தகவலைத் தேடி ஆதாரத்தைக் காட்டுகிறேன். பொருத்தம் அதிகமாக இருந்தாலும் பதில் தவறலாம். அது மருத்துவ நம்பகத்தன்மையின் சதவீதம் அல்ல. தனியான மருத்துவ மதிப்பீடு இன்னும் நடக்கவில்லை.
privacy|This tab keeps the chat in memory until reload or reset. The app server receives each new message. Optional developer research sends only approved public facts and topic labels. A downloaded export stays on your device.|चैट इस टैब की मेमोरी में रहती है। रीसेट या रीलोड से मिट जाती है। नया संदेश ऐप सर्वर को जाता है। वैकल्पिक शोध में केवल स्वीकृत सार्वजनिक तथ्य और विषय भेजे जाते हैं। डाउनलोड की हुई प्रति अलग रहती है।|Chat is tab ki memory mein rehti hai. Reload ya reset se hat jaati hai. Naya message app server ko jaata hai. Research mode mein sirf approved public facts aur topic labels provider ko jaate hain. Download ki hui file alag rehti hai.|இந்தத் தாவலை மீளேற்றினால் அல்லது உரையாடலை அழித்தால் நினைவில் உள்ள செய்திகள் நீங்கும். புதிய செய்தி செயலியின் சேவையகத்துக்குச் செல்லும். ஆய்வில் அங்கீகரித்த பொதுத் தகவல்களும் தலைப்புகளும் மட்டுமே வெளியே செல்லும். பதிவிறக்கிய கோப்பு தனியே இருக்கும்.
sources|I use selected WHO, Indian public health and CDC material. Open a numbered citation to check the original passage.|मैं WHO, भारतीय स्वास्थ्य संस्थाओं और CDC की सामग्री का उपयोग करता हूँ। मूल जानकारी के लिए उत्तर का स्रोत खोलें।|Main WHO, Bharat ki public health agencies aur CDC ki chuni hui jaankari use karta hoon. Jawab ke source par click karke original passage dekh sakte hain.|WHO, இந்திய சுகாதார அமைப்புகள் மற்றும் CDC தகவல்களைப் பயன்படுத்துகிறேன். மேற்கோள் எண்ணைத் திறந்து மூலத்தைப் பார்க்கலாம்.
farewell|Take care. Goodbye!|अपना ख्याल रखिए।|Apna khayal rakhna!|நலமாக இருங்கள்!
correction|Understood. I will clear the reminder. If any emergency symptoms are real or current, call 112 now.|समझ गया। यदि आपात लक्षण अभी हैं तो तुरंत 112 पर कॉल करें।|Samajh gaya. Agar emergency ke lakshan abhi hain toh turant 112 par call karein.|புரிந்தது. அவசர அறிகுறிகள் இப்போது இருந்தால் உடனே 112 ஐ அழைக்கவும்.
""".strip()
MESSAGES = {
    r[0]: dict(zip(LANGS, r[1:], strict=True)) for r in (x.split("|") for x in COPY.splitlines())
}
PATTERNS = {
    "reliability": r"confidence|how (?:accurate|reliable|sure)|trust (?:you|these)|accuracy|bharosa|भरोसा|विश्वसनीय|நம்ப|(?:medically|clinically) verified|fact.checked|trustworthy",
    "privacy": r"privacy|store[d]? (?:my|this|our)|save my|who can see|private|गोपनीय|सेव करते|தனியுரிமை|சேமி|(?:data|chat|conversation|messages?).*(?:stor|sav|retain|kept|record|share)",
    "sources": r"sources?|citations?|references?|where.*information|jaankari.*kaha|स्रोत|(?:info|data|facts?).*(?:kaha|kidhar|come from)|आधार|ஆதார",
    "capabilities": r"what can you|how can you help|capabilit|which (?:diseases|conditions)|kya.*kar sak|kisi bhi (?:disease|bimari)|kaun.*bimari|क्या कर सकते|किन (?:रोग|बीमार)|(?:questions?|topics?).*(?:answer|cover|support)|(?:நீங்கள்|உங்களால்).*செய்ய|என்ன செய்ய முடி",
    "farewell": r"\bbye\b|goodbye|see you|phir mil|alvida|अलविदा|போய் வருகிறேன்",
}


def interaction(q):
    if re.fullmatch(
        r"(?:that was (?:only )?a (?:test|simulation)|this is a synthetic test|ye sirf test tha|यह सिर्फ परीक्षण था|இது சோதனை மட்டும்)[.! ]*",
        q,
    ):
        return "correction"
    if any(re.search(pattern, q) for pattern in DISEASES.values()):
        return None
    if re.fullmatch(
        r"(?:hello|hi|hey|namaste|नमस्ते|வணக்கம்)(?:[ ,!]+(?:dost|bhai|friend|there|நண்பா|दोस्त|everyone))*[ !,.]*",
        q,
    ):
        return "greeting"
    for key, pattern in PATTERNS.items():
        if re.search(pattern, q):
            return key
    if re.search(
        r"\b(?:thanks?|thank you|shukriya|dhanyavaad)\b|appreciat(?:e it|ed)|धन्यवाद|शुक्रिया|நன்றி", q
    ) and not re.search(r"\?|\b(?:but|lekin|symptom|pain)\b", q):
        return "thanks"
