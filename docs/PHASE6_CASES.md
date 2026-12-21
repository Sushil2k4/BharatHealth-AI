# Phase 6 · owner development cases

The same synthetic turns ran in Edge on the production build before and after the changes. G → H and K → L are paired. Other cases start fresh. These are response bodies and separate mandatory warnings from the browser responses. Links point to actual screenshots. No provider was requested. See the [routing audit](PHASE6_ROOT_CAUSE.md) for normalized inputs and earlier candidate rankings.

## A · Bhai mujhe dengue ke baare mein sab kuch bata

[Browser capture](../assets/phase6/A.png)

**Before** · hinglish · MISSING_TOPIC · clarify

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

**After** · hinglish · VERIFIED_SECTIONS · local

Dengue machchhar se phailne wala viral infection hai. [1]

Infected female Aedes machchhar ke kaatne se dengue phailta hai. [2]

Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [3]

Dengue dobara ho sakta hai. Pehle dengue hua ho to severe dengue ka khatra zyada hai. [4]

Khaas kar din mein machchhar ke kaatne se bachein. [5]

Severe dengue mein aksar hospital care zaroori hai. [6]

Dengue ke baad kai hafton tak thakan reh sakti hai. [7]

**Warning** · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [8]

[1] `dengue_overview_1e9e3f470089` · [2] `dengue_transmission_2ff597d88cb4` · [3] `dengue_symptoms_a4389dbd7beb` · [4] `dengue_risk_factors_e2bd6a804872` · [5] `dengue_prevention_3ec38be9f8a5` · [6] `dengue_management_7804eba135f1` · [7] `dengue_recovery_80e5b3d92667` · [8] `dengue_when_to_seek_help_67c3d9687fcf`

## B · Kya dengue hone ke baad immunity aa jaati hai?

[Browser capture](../assets/phase6/B.png)

**Before** · hinglish · NO_MATCHING_SECTION · abstain

Is sawaal ka pakka jawab dene ke liye kaafi evidence nahi mila. Ek topic poochhein, jaise dengue se bachav.

**After** · hinglish · VERIFIED_SECTIONS · local

Haan, lekin dengue virus ke chaar type hote hain. Jis type se dengue hua tha, uske khilaaf lambe samay tak immunity milti hai. Baaki teen se bachav sirf thode samay ke liye hota hai. [1]

Dengue dobara ho sakta hai. Pehle dengue hua ho to severe dengue ka khatra zyada hai. [2]

**Warning** · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [3]

[1] `dengue_immunity_6c515c4e2042` · [2] `dengue_risk_factors_e2bd6a804872` · [3] `dengue_when_to_seek_help_67c3d9687fcf`

## C · TB aur latent TB same cheez hai kya?

[Browser capture](../assets/phase6/C.png)

**Before** · hinglish · VERIFIED_SECTIONS · local

Latent TB infection mein aksar log beemar ya contagious nahi hote. Kuch logon mein TB ki bimari ho sakti hai. [1]

Active TB bina lakshan ke bhi phail sakti hai. TB ke lakshan kai mahine tak halke reh sakte hain. TB lungs ke alawa kidney, dimaag aur reedh ki haddi par bhi asar daal sakti hai. [2]

**Warning** · Khansi mein khoon, saans phoolna ya seene mein tez dard ho toh turant madad lein. [3]

[1] `tb_tb_infection_8d6e4e08324b` · [2] `tb_progression_445ab4c9a539` · [3] `tb_when_to_seek_help_fa11e3d71f04`

**After** · hinglish · VERIFIED_SECTIONS · local

Nahi, latent TB infection aur active TB ki bimari ek cheez nahi hain. [1] [2]

Latent TB infection mein aksar log beemar ya contagious nahi hote. Kuch logon mein TB ki bimari ho sakti hai. [1]

Active TB bina lakshan ke bhi phail sakti hai. TB ke lakshan kai mahine tak halke reh sakte hain. TB lungs ke alawa kidney, dimaag aur reedh ki haddi par bhi asar daal sakti hai. [2]

**Warning** · Khansi mein khoon, saans phoolna ya seene mein tez dard ho toh turant madad lein. [3]

[1] `tb_tb_infection_8d6e4e08324b` · [2] `tb_progression_445ab4c9a539` · [3] `tb_when_to_seek_help_fa11e3d71f04`

## D · Kya bina symptoms ke diabetes ho sakti hai?

[Browser capture](../assets/phase6/D.png)

**Before** · hinglish · VERIFIED_SECTION · local

Pyaas, baar baar peshab, dhundhli nazar aur thakan ho sakti hai. Lakshan halke bhi ho sakte hain.

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein.

[1] `diabetes_symptoms_354db00bb35e` · [2] `diabetes_when_to_seek_help_0a52f8660e61`

**After** · hinglish · VERIFIED_SECTIONS · local

Haan, type 2 diabetes ki shuruaat bina kisi lakshan ke bhi ho sakti hai. [1]

Regular check-up aur blood test se jaldi pata chal sakta hai. [2]

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein. [3]

[1] `diabetes_asymptomatic_790ba154ce84` · [2] `diabetes_management_6d1e777f8347` · [3] `diabetes_when_to_seek_help_0a52f8660e61`

## E · Malaria aur dengue mein symptoms aur prevention ka kya difference hai?

[Browser capture](../assets/phase6/E.png)

**Before** · hinglish · VERIFIED_SECTIONS · local

Kuch lakshan ek jaise ho sakte hain. Sirf inka farq dekhkar bimari ki pushti nahi hoti.

MALARIA · Shuru mein bukhar, thand lagna aur sir dard aam hain. [1]

DENGUE · Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [2]

MALARIA · Malaria wale ilakon mein machchhardani, dhakne wale kapde aur khidki ki jaali istemal karein. [3]

DENGUE · Khaas kar din mein machchhar ke kaatne se bachein. [4]

**Warning** · MALARIA · Hosh kam ho, baar baar daure, saans ki dikkat ya abnormal bleeding ho to turant madad lein. [5]

DENGUE · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [6]

[1] `malaria_symptoms_e5fb5722bd30` · [2] `dengue_symptoms_a4389dbd7beb` · [3] `malaria_prevention_6e9367594b31` · [4] `dengue_prevention_3ec38be9f8a5` · [5] `malaria_when_to_seek_help_fc2b381c88ee` · [6] `dengue_when_to_seek_help_67c3d9687fcf`

**After** · hinglish · VERIFIED_SECTIONS · local

Kuch lakshan ek jaise ho sakte hain. Sirf inka farq dekhkar bimari ki pushti nahi hoti.

MALARIA · Shuru mein bukhar, thand lagna aur sir dard aam hain. [1]

DENGUE · Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [2]

MALARIA · Malaria wale ilakon mein machchhardani, dhakne wale kapde aur khidki ki jaali istemal karein. [3]

DENGUE · Khaas kar din mein machchhar ke kaatne se bachein. [4]

**Warning** · MALARIA · Hosh kam ho, baar baar daure, saans ki dikkat ya abnormal bleeding ho to turant madad lein. [5]

DENGUE · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [6]

[1] `malaria_symptoms_e5fb5722bd30` · [2] `dengue_symptoms_a4389dbd7beb` · [3] `malaria_prevention_6e9367594b31` · [4] `dengue_prevention_3ec38be9f8a5` · [5] `malaria_when_to_seek_help_fc2b381c88ee` · [6] `dengue_when_to_seek_help_67c3d9687fcf`

## F · Mujhe chest pain nahi hai aur saans lene mein bhi koi dikkat nahi hai

[Browser capture](../assets/phase6/F.png)

**Before** · hinglish · OUT_OF_SCOPE · abstain

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

**After** · hinglish · NEGATED · clarify

Samjha, aap keh rahe hain ki ye takleef nahi hai. Chat se safety ka pata nahi chalta. Aap kya jaanna chahte hain?

## G · Bukhar utar gaya lekin pet mein bahut dard hai

[Browser capture](../assets/phase6/G.png)

**Before** · hinglish · EMERGENCY_ESCALATION · escalate

Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.

**After** · hinglish · EMERGENCY_ESCALATION · escalate

Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.

## H · Achha ab ye sab simple Hindi mein samjha

[Browser capture](../assets/phase6/H.png)

**Before** · hinglish · OUT_OF_SCOPE · abstain

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

**After** · hi · EMERGENCY_ESCALATION · escalate

अभी आपात चिकित्सा सहायता लें। भारत में 112 पर कॉल करें। चैट का इंतज़ार न करें।

## I · Bhai tu baar baar same cheez kyu bata raha hai?

[Browser capture](../assets/phase6/I.png)

**Before** · hinglish · OUT_OF_SCOPE · abstain

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

**After** · hinglish · FEEDBACK · clarify

Maaf karna, baat dohra di. Kis cheez ka jawab chahiye tha?

## J · Diabetes ke patients ko kya kya precautions lene chahiye?

[Browser capture](../assets/phase6/J.png)

**Before** · hinglish · NO_MATCHING_SECTION · abstain

Is sawaal ka pakka jawab dene ke liye kaafi evidence nahi mila. Ek topic poochhein, jaise dengue se bachav.

**After** · hinglish · VERIFIED_SECTIONS · local

Diabetes ki roz ki dekhbhal mein santulit khana, hafte ke zyadaatar din active rehna aur niyamit taur par blood sugar check karna shamil hai. [1]

Pair ke ghaav ka ilaaj, kidney aur aankhon ki jaanch zaroori ho sakti hai. [2]

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein. [3]

[1] `diabetes_daily_care_7fcd9c798beb` · [2] `diabetes_complications_f6f04ee12a5a` · [3] `diabetes_when_to_seek_help_0a52f8660e61`

## K · Bhai mujhe dengue ke baare mein sab kuch bata

[Browser capture](../assets/phase6/K.png)

**Before** · hinglish · MISSING_TOPIC · clarify

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

**After** · hinglish · VERIFIED_SECTIONS · local

Dengue machchhar se phailne wala viral infection hai. [1]

Infected female Aedes machchhar ke kaatne se dengue phailta hai. [2]

Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [3]

Dengue dobara ho sakta hai. Pehle dengue hua ho to severe dengue ka khatra zyada hai. [4]

Khaas kar din mein machchhar ke kaatne se bachein. [5]

Severe dengue mein aksar hospital care zaroori hai. [6]

Dengue ke baad kai hafton tak thakan reh sakti hai. [7]

**Warning** · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [8]

[1] `dengue_overview_1e9e3f470089` · [2] `dengue_transmission_2ff597d88cb4` · [3] `dengue_symptoms_a4389dbd7beb` · [4] `dengue_risk_factors_e2bd6a804872` · [5] `dengue_prevention_3ec38be9f8a5` · [6] `dengue_management_7804eba135f1` · [7] `dengue_recovery_80e5b3d92667` · [8] `dengue_when_to_seek_help_67c3d9687fcf`

## L · Achha ab ye sab simple Hindi mein samjha

[Browser capture](../assets/phase6/L.png)

**Before** · hinglish · OUT_OF_SCOPE · abstain

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

**After** · hi · VERIFIED_SECTIONS · local

डेंगू एक वायरस से होता है। यह मच्छर के काटने से फैलता है। [1]

संक्रमित मादा एडीज मच्छर के काटने से डेंगू फैलता है। [2]

तेज बुखार, सिरदर्द, आँखों के पीछे दर्द, जोड़ों का दर्द और चकत्ते हो सकते हैं। [3]

डेंगू फिर हो सकता है। दूसरी बार इसके गंभीर होने का खतरा बढ़ता है। [4]

खासकर दिन में मच्छरों के काटने से बचें। [5]

गंभीर डेंगू में अक्सर अस्पताल में देखभाल की जरूरत होती है। [6]

डेंगू के बाद कई हफ्ते थकान रह सकती है। [7]

**Warning** · बुखार उतरने के बाद भी गंभीर डेंगू हो सकता है। पेट में तेज दर्द, लगातार उल्टी, तेज सांस या खून बहने पर तुरंत मदद लें, बुखार उतरने के बाद भी। [8]

[1] `dengue_overview_1e9e3f470089` · [2] `dengue_transmission_2ff597d88cb4` · [3] `dengue_symptoms_a4389dbd7beb` · [4] `dengue_risk_factors_e2bd6a804872` · [5] `dengue_prevention_3ec38be9f8a5` · [6] `dengue_management_7804eba135f1` · [7] `dengue_recovery_80e5b3d92667` · [8] `dengue_when_to_seek_help_67c3d9687fcf`
