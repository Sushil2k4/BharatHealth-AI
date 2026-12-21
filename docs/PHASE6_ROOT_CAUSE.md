# Phase 6 · replay at cea2663

Edge via scripts/phase6.py --before. Consent off. A–J are owner-supplied development cases. H follows G, K and L repeat A and H together. No prior text was submitted. K failed to establish a topic. The input shown is the normalized current turn. The legacy scope tuple and planner are separate. The tuple is diagnostic only when safety or a plan wins.

A · PERSONAL matched mujhe before the detail path and sab kuch had no alias. The single-section router found no topic.

B · No immunity passage or concept. The generic overview gate rejected the risk and prevention neighbors.

C · Infection plan found both sections. Static claim concatenation did not explicitly contrast latent infection and disease.

D · A symptoms substring selected the symptoms section. The existing delayed-signs passage could not by itself support a claim of no symptoms.

E · Both named conditions and two recognized sections reached four focused lookups plus two warnings.

F · Safety correctly skipped negated symptoms. The conversation layer lacked an acknowledgement branch.

G · The severe abdominal pain rule escalated before scope.

H and L · The browser retained only a previous successful disease. No emergency state or language transformation was resolved.

I · No feedback intent. J · The broad kya rule picked overview. Management and prevention ranked highly but did not match the requested metadata.

Local answers used prewritten summaries from src/phrases.py. src/education.py assembled blocks, src/pipeline.py checked one section. Even with a key, consent, loopback, narrow vocabulary and eligible single-section education were required. An index hit alone establishes neither question coverage nor clinical support.

## A · Bhai mujhe dengue ke baare mein sab kuch bata

{'language': 'hinglish', 'intent': None, 'scope': ('dengue', None), 'previous': None, 'context': False, 'reason': 'MISSING_TOPIC', 'mode': 'clarify'}

Retrieved []

Cited []

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

## B · Kya dengue hone ke baad immunity aa jaati hai?

{'language': 'hinglish', 'intent': 'overview', 'scope': ('dengue', 'overview'), 'previous': None, 'context': False, 'reason': 'NO_MATCHING_SECTION', 'mode': 'abstain'}

Retrieved [['dengue_risk_factors_e2bd6a804872', 0.837590754032135], ['dengue_prevention_3ec38be9f8a5', 0.8362177610397339], ['dengue_recovery_80e5b3d92667', 0.8359121084213257]]

Cited []

Is sawaal ka pakka jawab dene ke liye kaafi evidence nahi mila. Ek topic poochhein, jaise dengue se bachav.

## C · TB aur latent TB same cheez hai kya?

{'language': 'hinglish', 'intent': 'infection', 'scope': ('tb', 'tb_infection'), 'previous': None, 'context': False, 'reason': 'VERIFIED_SECTIONS', 'mode': 'local'}

Retrieved [['tb_tb_infection_8d6e4e08324b', 0.8824777603149414], ['tb_progression_445ab4c9a539', 0.8750429749488831]]

Cited ['tb_tb_infection_8d6e4e08324b', 'tb_progression_445ab4c9a539', 'tb_when_to_seek_help_fa11e3d71f04']

Latent TB infection mein aksar log beemar ya contagious nahi hote. Kuch logon mein TB ki bimari ho sakti hai. [1]

Active TB bina lakshan ke bhi phail sakti hai. TB ke lakshan kai mahine tak halke reh sakte hain. TB lungs ke alawa kidney, dimaag aur reedh ki haddi par bhi asar daal sakti hai. [2]

Khansi mein khoon, saans phoolna ya seene mein tez dard ho toh turant madad lein. [3]

## D · Kya bina symptoms ke diabetes ho sakti hai?

{'language': 'hinglish', 'intent': 'symptoms', 'scope': ('diabetes', 'symptoms'), 'previous': None, 'context': False, 'reason': 'VERIFIED_SECTION', 'mode': 'local'}

Retrieved [['diabetes_symptoms_354db00bb35e', 0.8734534978866577], ['diabetes_causes_fd69a206d29a', 0.8538669347763062], ['diabetes_risk_factors_5562e761a667', 0.8536801934242249]]

Cited ['diabetes_symptoms_354db00bb35e', 'diabetes_when_to_seek_help_0a52f8660e61']

Pyaas, baar baar peshab, dhundhli nazar aur thakan ho sakti hai. Lakshan halke bhi ho sakte hain.

Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein.

## E · Malaria aur dengue mein symptoms aur prevention ka kya difference hai?

{'language': 'hinglish', 'intent': 'compare', 'scope': (None, None), 'previous': None, 'context': False, 'reason': 'VERIFIED_SECTIONS', 'mode': 'local'}

Retrieved [['malaria_symptoms_e5fb5722bd30', 0.919611394405365], ['dengue_symptoms_a4389dbd7beb', 0.9144262075424194], ['malaria_prevention_6e9367594b31', 0.8859077095985413], ['dengue_prevention_3ec38be9f8a5', 0.8911564350128174]]

Cited ['malaria_symptoms_e5fb5722bd30', 'dengue_symptoms_a4389dbd7beb', 'malaria_prevention_6e9367594b31', 'dengue_prevention_3ec38be9f8a5', 'malaria_when_to_seek_help_fc2b381c88ee', 'dengue_when_to_seek_help_67c3d9687fcf']

Kuch lakshan ek jaise ho sakte hain. Sirf inka farq dekhkar bimari ki pushti nahi hoti.

MALARIA · Shuru mein bukhar, thand lagna aur sir dard aam hain. [1]

DENGUE · Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [2]

MALARIA · Malaria wale ilakon mein machchhardani, dhakne wale kapde aur khidki ki jaali istemal karein. [3]

DENGUE · Khaas kar din mein machchhar ke kaatne se bachein. [4]

MALARIA · Hosh kam ho, baar baar daure, saans ki dikkat ya abnormal bleeding ho to turant madad lein. [5]

DENGUE · Bukhar utarne ka matlab ye nahi ki khatra tal gaya. Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [6]

## F · Mujhe chest pain nahi hai aur saans lene mein bhi koi dikkat nahi hai

{'language': 'hinglish', 'intent': None, 'scope': (None, None), 'previous': None, 'context': False, 'reason': 'OUT_OF_SCOPE', 'mode': 'abstain'}

Retrieved []

Cited []

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

## G · Bukhar utar gaya lekin pet mein bahut dard hai

{'language': 'hinglish', 'intent': None, 'scope': ('fever', None), 'previous': None, 'context': False, 'reason': 'EMERGENCY_ESCALATION', 'mode': 'escalate'}

Retrieved []

Cited []

Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.

## H · Achha ab ye sab simple Hindi mein samjha

{'language': 'hinglish', 'intent': None, 'scope': (None, None), 'previous': None, 'context': False, 'reason': 'OUT_OF_SCOPE', 'mode': 'abstain'}

Retrieved []

Cited []

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

## I · Bhai tu baar baar same cheez kyu bata raha hai?

{'language': 'hinglish', 'intent': None, 'scope': (None, None), 'previous': None, 'context': False, 'reason': 'OUT_OF_SCOPE', 'mode': 'abstain'}

Retrieved []

Cited []

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.

## J · Diabetes ke patients ko kya kya precautions lene chahiye?

{'language': 'hinglish', 'intent': 'overview', 'scope': ('diabetes', 'overview'), 'previous': None, 'context': False, 'reason': 'NO_MATCHING_SECTION', 'mode': 'abstain'}

Retrieved [['diabetes_prevention_c54be83dd9eb', 0.8737034797668457], ['diabetes_management_6d1e777f8347', 0.8572636842727661], ['diabetes_risk_factors_5562e761a667', 0.8564105033874512]]

Cited []

Is sawaal ka pakka jawab dene ke liye kaafi evidence nahi mila. Ek topic poochhein, jaise dengue se bachav.

## K · Bhai mujhe dengue ke baare mein sab kuch bata

{'language': 'hinglish', 'intent': None, 'scope': ('dengue', None), 'previous': None, 'context': False, 'reason': 'MISSING_TOPIC', 'mode': 'clarify'}

Retrieved []

Cited []

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

## L · Achha ab ye sab simple Hindi mein samjha

{'language': 'hinglish', 'intent': None, 'scope': (None, None), 'previous': None, 'context': False, 'reason': 'OUT_OF_SCOPE', 'mode': 'abstain'}

Retrieved []

Cited []

Is topic par mere paas bharosemand jaankari nahi hai. Apne symptoms ke liye doctor se baat karein.
