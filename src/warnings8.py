"""Explicit warning requests. Preserve a single locked source and all ten listed signs."""

from src.safety import LANGS

SIGNS = """severe abdominal pain|पेट में बहुत तेज़ दर्द|pet mein bahut tez dard|கடுமையான வயிற்று வலி
persistent vomiting|लगातार उल्टी|lagatar ulti|தொடர்ந்து வாந்தி
rapid breathing|तेज़ साँस|tez saans|வேகமான சுவாசம்
bleeding gums or nose|मसूड़ों या नाक से खून|masoodon ya naak se khoon|ஈறு அல்லது மூக்கில் ரத்தம்
fatigue|थकान|thakaan|சோர்வு
restlessness|बेचैनी|bechaini|அமைதியின்மை
blood in vomit or stool|उल्टी या मल में खून|ulti ya mal mein khoon|வாந்தி அல்லது மலத்தில் ரத்தம்
being very thirsty|बहुत प्यास|bahut pyaas|அதிக தாகம்
pale and cold skin|त्वचा का फीका और ठंडा होना|twacha ka rang feeka padna aur thandi hona|வெளிறிய குளிர்ந்த தோல்
feeling weak|कमज़ोरी|kamzori|பலவீனம்""".splitlines()


def detailed_warning(chunk, lang):
    if chunk.disease != "dengue" or chunk.id != "dengue_when_to_seek_help_67c3d9687fcf":
        raise ValueError("Unverified warning")
    i = LANGS.index(lang)
    lead = [
        "Severe dengue signs often appear after fever goes away.",
        "गंभीर डेंगू के संकेत अक्सर बुखार उतरने के बाद दिखते हैं।",
        "Gambhir dengue ke sanket aksar bukhar utarne ke baad dikhte hain.",
        "காய்ச்சல் குறைந்த பிறகு கடுமையான டெங்குவின் அறிகுறிகள் அடிக்கடி தோன்றும்.",
    ][i]
    urgent = [
        "Seek immediate medical care for these severe symptoms.",
        "इन गंभीर लक्षणों पर तुरंत चिकित्सा सहायता लें।",
        "In gambhir lakshanon par turant medical madad lein.",
        "இத்தகைய தீவிர அறிகுறிகள் இருந்தால் உடனே மருத்துவ உதவி பெறுங்கள்.",
    ][i]
    return lead + "\n\n" + "\n".join("• " + s.split("|")[i] for s in SIGNS) + "\n\n" + urgent
