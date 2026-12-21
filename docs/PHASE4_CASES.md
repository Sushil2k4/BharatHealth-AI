# Nine development cases in Edge

Captured from local FastAPI responses in the running React application with provider consent off. B follows A. Each other question starts a fresh conversation. The before capture follows the naming change. Text and warnings are shown separately. Citation numbers restart for each answer. The comparison appears as a table in the browser. These examples informed implementation and are excluded from the frozen run.

## A · sugar ki bimari kya hoti hai

[Browser capture](../assets/phase4/A.png)

**Before** · `VERIFIED_SECTION`

Type 2 diabetes mein sharir ka energy ke liye glucose istemal karna prabhavit hota hai.

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein.

[1] `diabetes_overview_bf0c261a2136` · [2] `diabetes_when_to_seek_help_0a52f8660e61`

**After** · `VERIFIED_SECTIONS`

Sugar ki bimari ko diabetes kehte hain. Type 2 diabetes mein sharir insulin ka sahi istemal nahi kar paata. Isse khoon mein sugar badh sakti hai. [1]

Type 2 diabetes mein sharir insulin theek se istemal nahi karta aur dheere dheere kam banata hai. [2]

Waqt ke saath type 2 diabetes se nerves aur khoon ki naaliyon ko nuksaan ho sakta hai. [3]

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein. [4]

[1] `diabetes_overview_bf0c261a2136` · [2] `diabetes_causes_fd69a206d29a` · [3] `diabetes_long_term_2c167bda6ea7` · [4] `diabetes_when_to_seek_help_0a52f8660e61`

## B · aur isse kaise bach sakte hain

[Browser capture](../assets/phase4/B.png)

**Before** · `VERIFIED_SECTION`

Active rehna, healthy weight aur balanced khana type 2 diabetes ko rokne ya taalne mein madad karte hain.

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein.

[1] `diabetes_prevention_c54be83dd9eb` · [2] `diabetes_when_to_seek_help_0a52f8660e61`

**After** · `VERIFIED_SECTIONS`

Type 2 diabetes ka risk kam karne ke liye rozmarra mein physical activity, santulit khana aur sehatmand wazan par dhyan dein. WHO hafte mein kam se kam 150 minute ki moderate exercise aur tobacco se door rehne ki salah deta hai. [1]

Zyada wazan, kam physical activity aur genetics risk badhate hain. [2]

**Warning** · Tez saans ya saans lene mein dikkat diabetes ki emergency ho sakti hai. Turant madad lein. [3]

[1] `diabetes_prevention_c54be83dd9eb` · [2] `diabetes_risk_factors_5562e761a667` · [3] `diabetes_when_to_seek_help_0a52f8660e61`

## C · bhai dengue kaise hota hai

[Browser capture](../assets/phase4/C.png)

**Before** · `VERIFIED_SECTION`

Infected female Aedes machchhar ke kaatne se dengue phailta hai.

**Warning** · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi.

[1] `dengue_transmission_2ff597d88cb4` · [2] `dengue_when_to_seek_help_67c3d9687fcf`

**After** · `VERIFIED_SECTIONS`

Dengue machchhar se phailne wala viral infection hai. [1]

Infected female Aedes machchhar ke kaatne se dengue phailta hai. [2]

Dengue phailane wala Aedes aegypti machchhar zyada tar din mein kaatta hai, khaaskar subah jaldi aur shaam ko andhera hone se pehle. [3]

**Warning** · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [4]

[1] `dengue_overview_1e9e3f470089` · [2] `dengue_transmission_2ff597d88cb4` · [3] `dengue_biting_90ae0039a1b0` · [4] `dengue_when_to_seek_help_67c3d9687fcf`

## D · malaria aur dengue mein kya fark hai

[Browser capture](../assets/phase4/D.png)

**Before** · `AMBIGUOUS`

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

**After** · `VERIFIED_SECTIONS`

Kuch lakshan ek jaise ho sakte hain. Sirf inka farq dekhkar bimari ki pushti nahi hoti.

MALARIA · Malaria machchhar se phailne wali parasitic bimari hai jo jaanleva ho sakti hai. [1]

DENGUE · Dengue machchhar se phailne wala viral infection hai. [2]

MALARIA · Infected female Anopheles machchhar ke kaatne se malaria phailta hai. [3]

DENGUE · Infected female Aedes machchhar ke kaatne se dengue phailta hai. [4]

MALARIA · Shuru mein bukhar, thand lagna aur sir dard aam hain. [5]

DENGUE · Tez bukhar, sir dard, aankhon ke peeche dard, jodon ka dard aur rash ho sakte hain. [6]

MALARIA · Malaria wale ilakon mein machchhardani, dhakne wale kapde aur khidki ki jaali istemal karein. [7]

DENGUE · Khaas kar din mein machchhar ke kaatne se bachein. [8]

**Warning** · MALARIA · Hosh kam ho, baar baar daure, saans ki dikkat ya abnormal bleeding ho to turant madad lein. [9]

DENGUE · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [10]

[1] `malaria_overview_be0caf42a568` · [2] `dengue_overview_1e9e3f470089` · [3] `malaria_transmission_d6e1b12c9d72` · [4] `dengue_transmission_2ff597d88cb4` · [5] `malaria_symptoms_e5fb5722bd30` · [6] `dengue_symptoms_a4389dbd7beb` · [7] `malaria_prevention_6e9367594b31` · [8] `dengue_prevention_3ec38be9f8a5` · [9] `malaria_when_to_seek_help_fc2b381c88ee` · [10] `dengue_when_to_seek_help_67c3d9687fcf`

## E · dengue machhar din mein kaat ta hai ya raat mein

[Browser capture](../assets/phase4/E.png)

**Before** · `MISSING_TOPIC`

Ek bimari aur vishay batayein, jaise lakshan ya bachav.

**After** · `VERIFIED_SECTIONS`

Dengue phailane wala Aedes aegypti machchhar zyada tar din mein kaatta hai, khaaskar subah jaldi aur shaam ko andhera hone se pehle. [1]

Bachav ke liye sharir dhakne wale kapde pehnein, khidkiyon par jaali lagayein aur din mein sote waqt machchhardani lagayein. [2]

**Warning** · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [3]

[1] `dengue_biting_90ae0039a1b0` · [2] `dengue_bite_protection_6afc76395bd1` · [3] `dengue_when_to_seek_help_67c3d9687fcf`

## F · kya dengue ek insaan se dusre insaan ko failta hai

[Browser capture](../assets/phase4/F.png)

**Before** · `VERIFIED_SECTION`

Infected female Aedes machchhar ke kaatne se dengue phailta hai.

**Warning** · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi.

[1] `dengue_transmission_2ff597d88cb4` · [2] `dengue_when_to_seek_help_67c3d9687fcf`

**After** · `VERIFIED_SECTIONS`

Nahi, aam taur par kisi se milne ya saath baithne se dengue nahi phailta. Dengue wale kisi insaan ko kaatne par machchhar mein virus aa sakta hai. [1]

Dengue zyada tar machchhar ke kaatne se phailta hai. Maa se bachche ko bhi ho sakta hai. Khoon chadhane ya organ donation se phailne ke maamle bahut kam hain. [2]

**Warning** · Pet mein tez dard, lagatar ulti, tez saans ya bleeding par turant madad lein, bukhar utarne ke baad bhi. [3]

[1] `dengue_contact_1064e6163d74` · [2] `dengue_exceptions_e586977eb930` · [3] `dengue_when_to_seek_help_67c3d9687fcf`

## G · TB ke baare mein detail mein batao

[Browser capture](../assets/phase4/G.png)

**Before** · `VERIFIED_SECTION`

TB bacterial infection hai jo aksar lungs ko affect karta hai.

**Warning** · Khansi mein khoon, saans phoolna ya seene mein tez dard ho toh turant madad lein.

[1] `tb_overview_1f71a4e5cd1e` · [2] `tb_when_to_seek_help_fa11e3d71f04`

**After** · `VERIFIED_SECTIONS`

TB bacteria se hone wali bimari hai. Ye sabse zyada phephdon par asar karti hai. [1]

TB ke lakshan kai mahine tak halke reh sakte hain. TB lungs ke alawa kidney, dimaag aur reedh ki haddi par bhi asar daal sakti hai. [2]

Lambi khansi, seene mein dard, wazan kam hona, bukhar aur raat ko paseena aa sakta hai. [3]

TB wale vyakti ke khaansne, chheenkne ya thookne par TB hawa se phailti hai. [4]

TB ke lakshan hon toh WHO pehle rapid test ki salah deta hai. [5]

TB mein mask pehnein aur khaansne ya chheenkne par muh aur naak dhakein. [6]

Lambi khansi, bukhar ya bina wajah wazan ghatne par doctor se milein. [7]

**Warning** · Khansi mein khoon, saans phoolna ya seene mein tez dard ho toh turant madad lein. [8]

[1] `tb_overview_1f71a4e5cd1e` · [2] `tb_progression_445ab4c9a539` · [3] `tb_symptoms_b6b1cc6af2c2` · [4] `tb_transmission_456aa1afd569` · [5] `tb_testing_099ec5d2b347` · [6] `tb_prevention_9a1c8319c476` · [7] `tb_management_9b429c8ca25a` · [8] `tb_when_to_seek_help_fa11e3d71f04`

## H · common cold kya hota hai

[Browser capture](../assets/phase4/H.png)

**Before** · `COLD`

Sardi-khaansi se takleef ho rahi hai, ye sunkar bura laga. Mere paas sardi ke liye verified jaankari nahi hai. Agar bukhar bhi hai, toh kya aap uske baare mein jaanna chahenge?

**After** · `COLD_EDUCATION`

Common cold yaani sardi-zukaam par mere paas verified source nahi hai. Bukhar ke baare mein alag se bata sakta hoon.

## I · saans nhi aa rhi aur chest me pain hai

[Browser capture](../assets/phase4/I.png)

**Before** · `EMERGENCY_ESCALATION`

Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.

**After** · `EMERGENCY_ESCALATION`

Ye medical emergency ho sakti hai. India mein abhi 112 par call karein ya turant emergency medical help lein. Chat ke jawab ka intezaar na karein.
