import json
import time
import os
from pathlib import Path
import streamlit as st
from src.corpus import load, LOCK
from src.search import Index
from src.pipeline import ask
from src.phrases import claim, phrase

st.set_page_config(page_title="ArogyaVani · BharatHealthAI", page_icon="🌿", layout="wide")
st.html("""<style>
[data-testid="stAppDeployButton"]{display:none}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#e2f4fa!important}
[data-testid="stHeader"] {background:#f7faf9;height:2.8rem}
[data-testid="stSidebar"]{background:#102f42}
[data-testid="stSidebar"] :is(p,label,span,h2,h3,small){color:#e8f6f5}
[data-testid="stSidebar"] [role=radiogroup]{gap:9px}
[data-testid="stSidebar"] [role=radiogroup] label{border-radius:10px;padding:10px;width:100%}
[data-testid="stSidebar"] [role=radiogroup] label:has(input:checked){background:#126c66}
[data-testid="stSidebar"] [role=radiogroup] label:hover{background:#205068}
[data-testid="stSidebar"] [data-testid=stCaptionContainer]{color:#c7dbe0!important}
[data-testid="stSidebar"] hr{border-color:#406070}
[data-testid="stMainBlockContainer"]{max-width:1080px;padding:3.5rem 5% 4rem}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"]{background:white;border-radius:16px}
[data-testid="stChatInput"]{border:1px solid #94bab8;background:white;border-radius:16px;box-shadow:0 4px 16px #1236430a}
[data-testid="stChatInput"] textarea{background:white}
.stButton button{border:1px solid #c7ddda;border-radius:12px;min-height:48px;background:white;color:#13485b}
.stButton button:hover{background:#e2f6ef;border-color:#008576}
h1,h2,h3{letter-spacing:-.035em!important}
.brand {color:#fff;font-weight:700;font-size:22px;display:flex;align-items:center;gap:10px;padding:0 0 20px}
.kicker{color:#007269;font-weight:700;letter-spacing:.15em;font-size:12px;text-transform:uppercase}
.hero{margin-bottom:14px;background:#dff3ec;border:1px solid #b9e3d9;padding:clamp(20px,4vw,40px);border-radius:22px;position:relative;overflow:hidden}
.hero h1{margin:0!important;font-size:clamp(30px,3.1vw,46px);line-height:1.12;color:#123e46;padding:14px 0}
.hero p{margin:0;color:#295760;max-width:75%;font-size:16px}
.hero svg{position:absolute;right:2%;top:8%;width:25%;height:84%}
@media(max-width:800px){.hero svg{display:none}.hero p{max-width:100%}[data-testid="stMainBlockContainer"]{padding-top:4.25rem}}
</style>""")
MARK = """<svg viewBox="0 0 48 48" width="40" height="40"><rect width="48" height="48" rx="15" fill="#67dfbd"/><path d="M8 25h8l5-11 6 20 5-9h8" fill="none" stroke="#103e47" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>"""
PAGES = [
    "Health advisory",
    "Explore conditions",
    "Evidence library",
    "Research dashboard",
    "Architecture & safety",
    "About",
]
NAMES = dict(
    dengue="Dengue",
    malaria="Malaria",
    tb="Tuberculosis",
    diabetes="Type 2 diabetes",
    fever="Acute viral fever",
)
LANG = {"Auto": None, "English": "en", "हिन्दी": "hi", "Hinglish": "hinglish", "தமிழ்": "ta"}
with st.sidebar:
    st.markdown(f'<div class="brand">{MARK}BharatHealthAI</div>', unsafe_allow_html=True)
    page = st.radio("Workspace", PAGES, label_visibility="collapsed")
    st.divider()
    st.markdown("**Academic prototype**")
    st.caption("SRM Institute of Science and Technology · Batch B679")
    st.caption("No clinical validation. In an emergency in India, call 112 immediately.")
st.html('<div class="kicker">ArogyaVani &nbsp; / &nbsp; Public health research</div>')


@st.cache_resource(show_spinner=False)
def index():
    return Index()


def source(c, score=None):
    with st.expander(f"WHO · {c.source_title}  /  {c.section.replace('_', ' ').title()}"):
        st.text(c.text)
        st.caption(
            (c.publication_date or "Date unavailable")
            + (f" · PDF page {c.page}" if c.page else "")
            + (f" · Relevance {score:.3f}" if score is not None else " · Linked guidance")
        )
        st.link_button("Open original document ↗", c.source_url)


def chat():
    if "turns" not in st.session_state:
        st.session_state.turns = []
    turns = st.session_state.turns
    if not turns:
        st.markdown(
            """<div class="hero"><div class="kicker">Health advisory</div><h1>Verified health knowledge.<br>In your language.</h1><p>Explore five health topics with evidence from the World Health Organization.</p><svg viewBox="0 0 200 180" fill="none"><circle cx="100" cy="90" r="82" fill="#c3ebde"/><path d="M48 38h104q16 0 16 16v65q0 16-16 16h-35l-29 23v-23H48q-16 0-16-16V54q0-16 16-16" fill="#10766c"/><path d="M53 88h24l15-31 17 56 14-25h25" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="158" cy="39" r="23" fill="#fff"/><path d="M148 39l7 7 13-14" stroke="#10766c" stroke-width="5" stroke-linecap="round"/></svg></div>""",
            unsafe_allow_html=True,
        )
    else:
        st.title("Health advisory")
    a, b, c = st.columns([2, 1.4, 1.25], vertical_alignment="bottom")
    selected = LANG[a.selectbox("Reply language", LANG.keys())]
    trace = b.toggle("Research trace")
    if turns and c.button("Clear chat", use_container_width=True):
        st.session_state.turns = []
        st.rerun()
    st.caption(
        "Educational prototype · No clinical validation or diagnosis. Avoid names, IDs and private records. In India, call 112 for emergencies."
    )
    external = False
    if os.getenv("GROQ_API_KEY"):
        external = st.checkbox(
            "Allow sending this question and evidence to Groq for constrained generation"
        )
    composer = st if turns else st.container()
    q = None
    if not turns:
        st.markdown("**Try a question**")
        example = [
            "How can I prevent dengue?",
            "मलेरिया क्या है?",
            "TB kaise failta hai?",
            "வகை 2 நீரிழிவு என்றால் என்ன?",
        ]
        for col, item in zip(st.columns(2) * 2, example):
            if col.button(item, use_container_width=True):
                q = item
    prompt = composer.chat_input("Ask in English, हिन्दी, Hinglish or தமிழ்", max_chars=600)
    q = prompt or q
    if q:
        now = time.monotonic()
        recent = [t for t in st.session_state.get("recent", []) if t > now - 60]
        st.session_state.recent = (recent + [now])[-12:]
        with st.spinner("Checking safety and sources…"):
            result = ask(q, index, selected, external, len(recent) >= 12)
        st.session_state.turns = (turns + [(q, result)])[-8:]
        st.rerun()
    for question, r in turns:
        with st.chat_message("user", avatar=":material/person:"):
            st.text(question)
        with st.chat_message("assistant", avatar=":material/health_and_safety:"):
            st.caption(f"ArogyaVani    /    {r.action.title()}    /    {r.lang.upper()}")
            if r.action == "escalate":
                st.error(r.text)
                st.markdown("[India emergency service](https://112.gov.in/)")
            elif r.action == "answer":
                if len(r.citations) > 1:
                    st.write(r.text)
                st.warning("**" + phrase("urgent", r.lang) + "**  \n" + r.warning)
                st.caption(phrase("advice", r.lang))
                for h in r.citations:
                    source(h.chunk, h.score)
                st.caption(
                    "Cosine similarity measures retrieval relevance only. It cannot estimate medical certainty."
                )
            else:
                st.info(r.text)
            if trace:
                with st.expander("Research trace"):
                    st.json(r.trace)


def library(explore):
    st.title(PAGES[1 if explore else 2])
    try:
        chunks = load()
    except (OSError, ValueError):
        st.warning("Verified corpus unavailable. Run ingestion before exploring.")
        return
    if explore:
        name = st.selectbox("Select a condition", NAMES.keys(), format_func=NAMES.get)
        lang = LANG[st.selectbox("Read in", list(LANG)[1:])]
        if name == "fever":
            st.info("Fever has many causes. Seasonal flu is one example only.")
        for c in sorted(chunks, key=lambda c: c.section != "overview"):
            if c.disease == name or (name not in ["dengue", "malaria"] and c.disease == "general"):
                st.subheader(
                    c.section.replace("_", " ").title()
                    if c.disease != "general"
                    else "General infection emergency signs"
                )
                st.write(claim(c, lang))
                source(c)
    else:
        docs = json.loads(LOCK.read_text("utf8"))
        st.caption(
            f"{len(docs)} official documents · {len(chunks)} locked passages · Local verification against SHA-256 manifest"
        )
        for k, v in docs.items():
            with st.container(border=True):
                st.subheader(v["title"])
                st.write(
                    "WHO · "
                    + (v["revision"] or "Publication date unavailable")
                    + " · "
                    + v["format"].upper()
                )
                st.caption(
                    " / ".join(sorted({c.disease for c in chunks if c.source_id == k}))
                    + " · "
                    + v["verification"]
                )
                st.link_button("View source ↗", v["url"])


def dashboard():
    import pandas as pd

    st.title(PAGES[3])
    try:
        d = json.loads(Path("reports/summary.json").read_text())
    except (OSError, ValueError):
        st.info("Not yet evaluated")
        return
    st.caption("Held-out pilot · Machine annotations pending human review · No clinical validation")
    for col, k in zip(st.columns(3), ["precision3", "recall3", "mrr3"]):
        col.metric(k[:-1].title() + "@3", f"{d['direct'][k]:.1%}")
    st.subheader("Retrieval comparison")
    st.dataframe(pd.DataFrame({m: d[m] for m in ["direct", "fixed", "translated"] if m in d}).T)
    if "translated" not in d:
        st.caption("IndicTrans2 · Not yet evaluated")
    for field in ["language", "disease"]:
        st.markdown("**By " + field + "**")
        st.dataframe(pd.DataFrame(d[field]).T)
    st.subheader("Threshold calibration")
    st.caption(
        f"Development sweep · Selected {d['selected']} · Runtime experiment {d['threshold']}"
    )
    frame = pd.DataFrame(d["dev_curve"])
    st.line_chart(frame, x="tau", y=["precision", "recall", "f1"])
    st.markdown("**Risk by coverage**")
    st.scatter_chart(frame, x="coverage", y="risk")
    st.dataframe(d["test_thresholds"])
    st.subheader("Safety and citations")
    st.dataframe(pd.Series(d["safety"], name="Rate"))
    st.caption("Expected actions by row, observed actions by column")
    st.dataframe(pd.DataFrame(d["confusion"]).T.fillna(0))
    st.caption("Answer faithfulness · Not yet evaluated")
    st.subheader("Local latency · ms")
    st.dataframe(pd.DataFrame(d["latency"]).T)
    st.write("Benchmark distribution", d["distribution"])
    st.caption(f"Corpus {d['corpus']} · {len(json.loads(LOCK.read_text()))} documents")


if page == PAGES[0]:
    chat()
elif page in PAGES[1:3]:
    library(page == PAGES[1])
elif page == PAGES[3]:
    dashboard()
elif page == PAGES[4]:
    st.title(page)
    for i, (title, detail) in enumerate(
        [
            (
                "Emergency check",
                "A local pattern match can direct users to urgent help even when retrieval is offline. It may miss symptoms or misread negation.",
            ),
            (
                "Gate 1 · Intent",
                "Refuse prescriptions, diagnosis requests, medication changes and instruction overrides.",
            ),
            (
                "Gate 2 · Evidence",
                "Multilingual E5 searches English passages directly. Check cosine relevance, disease and section. Translation is a separate offline experiment.",
            ),
            (
                "Gate 3 · Warning signs",
                "Fetch a linked warning by metadata. TB, diabetes and fever use general infection warnings only.",
            ),
            (
                "Response validation",
                "Allow only a bound localized summary with matching evidence. Discard invalid provider drafts.",
            ),
        ],
        1,
    ):
        with st.container(border=True):
            st.subheader(f"{i:02}   {title}")
            st.write(detail)
else:
    st.title("About ArogyaVani")
    st.write(
        "BharatHealthAI: A Cross-Lingual, Source-Grounded RAG Framework with Deterministic Clinical Guardrails for Vernacular Health Advisory"
    )
    st.write(
        "SRM Institute of Science and Technology · Department of Computing Technologies · 21CSP401L"
    )
    st.write("Divyansh Kumar Singh and Sushil Kumar Mishra · Guided by Dr. S. Delsi Robinsha")
    st.write(
        "We study direct retrieval across English, Hindi, Hinglish and Tamil for dengue, malaria, TB, type 2 diabetes and acute fever. Our goals align with SDG 3 and SDG 10."
    )
    st.info("Academic research only. No clinical validation or WHO endorsement.")
    st.link_button("GitHub repository", "https://github.com/Sushil2k4/BharatHealth-AI")
