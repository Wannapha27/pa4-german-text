import io
import json
import re

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

AUTHOR = "Wannapha Phimsan (KK)"
DEFAULT_MODEL = "gemini-3.5-flash"

st.set_page_config(page_title="German Text Lab", page_icon="🇩🇪", layout="wide")

# ---------------------------------------------------------------- helpers
@st.cache_resource
def get_client():
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def build_prompt(text, level, n_vocab, n_cloze):
    return f"""
You are a German teacher for Thai learners and a computational linguist.
The learner's level is CEFR {level}. Analyze the German passage below.

Return ONLY valid JSON with exactly this structure:
{{
  "summary_th": "สรุปเนื้อหา 2-3 ประโยคเป็นภาษาไทย",
  "vocab": [
    {{
      "word": "form as it appears in the text",
      "lemma": "dictionary form (nouns: with article, e.g. 'der Hund'; verbs: infinitive)",
      "pos": "Noun | Verb | Adjective | Adverb | Preposition | Other",
      "gender_or_conjugation": "for nouns: der/die/das + plural form; for verbs: 3rd person present + Perfekt; otherwise ''",
      "thai": "คำแปลภาษาไทย",
      "english": "short English gloss",
      "cefr": "A1 | A2 | B1 | B2 | C1 | C2",
      "synonyms": "1-3 German synonyms or near-synonyms, each with a short Thai gloss, separated by ' / ' (e.g. 'sich freuen (ดีใจ) / glücklich sein (มีความสุข)'). Use '' only if none exist",
      "word_family": "2-3 related words from the same word family (e.g. noun/verb/adjective forms) with Thai gloss, separated by ' / '",
      "antonym": "one German antonym with Thai gloss, or ''",
      "example_de": "NEW simple example sentence in German (not copied from the passage)",
      "example_th": "คำแปลประโยคตัวอย่างเป็นภาษาไทย"
    }}
  ],
  "grammar_notes": [
    {{"point": "grammar point found in the text", "explanation_th": "อธิบายเป็นภาษาไทย", "evidence": "sentence fragment from text"}}
  ],
  "cloze": [
    {{
      "sentence": "sentence from the passage with ONE word replaced by ______",
      "answer": "missing word",
      "options": ["4 options including the answer"],
      "explanation_th": "อธิบายว่าทำไมตอบข้อนี้ (ไวยากรณ์/ความหมาย)"
    }}
  ]
}}

Rules:
- Pick exactly {n_vocab} vocabulary items that are most useful for a {level} learner (skip very basic words like 'und', 'ist').
- Sort "vocab" from easiest to hardest CEFR level.
- Create exactly {n_cloze} cloze questions; vary the tested item (article case, verb form, preposition, vocabulary).
- Give 3-5 grammar notes.
- Synonyms must differ slightly in nuance or register; briefly note the nuance in Thai in the gloss when it matters.
- Make sure Thai is natural and gender/plural information is correct.

PASSAGE:
\"\"\"{text}\"\"\"
"""


def parse_json(raw):
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    return json.loads(raw)


def analyze(text, level, n_vocab, n_cloze, model):
    resp = get_client().models.generate_content(
        model=model,
        contents=build_prompt(text, level, n_vocab, n_cloze),
        config=types.GenerateContentConfig(
            response_mime_type="application/json", temperature=0.3
        ),
    )
    return parse_json(resp.text)


def to_excel(sheets):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
    return buf.getvalue()


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("⚙️ ตั้งค่า")
    level = st.select_slider("ระดับผู้เรียน (CEFR)", ["A1", "A2", "B1", "B2"], value="A2")
    n_vocab = st.slider("จำนวนคำศัพท์", 5, 30, 12)
    n_cloze = st.slider("จำนวนข้อ cloze test", 3, 15, 8)
    model = st.text_input("Gemini model", DEFAULT_MODEL)
    st.divider()
    st.caption(f"สร้างโดย **{AUTHOR}**")
    st.caption("Programming for NLP · PA 4")

# ---------------------------------------------------------------- main
st.title("🇩🇪 German Text Lab")
st.markdown(
    "วางบทความภาษาเยอรมัน (หรืออัปโหลดไฟล์ CSV/Excel) แล้วให้ AI สร้าง "
    "**ตารางคำศัพท์ + บทสรุป + จุดไวยากรณ์ + แบบฝึก cloze test** สำหรับคนไทย"
)

source = st.radio("แหล่งข้อความ", ["พิมพ์/วางข้อความ", "อัปโหลด CSV/Excel"], horizontal=True)
text = ""

if source == "พิมพ์/วางข้อความ":
    text = st.text_area(
        "บทอ่านภาษาเยอรมัน",
        height=220,
        placeholder="Beispiel: Ich wohne in Bangkok und studiere Informationswissenschaft ...",
    )
else:
    up = st.file_uploader("ไฟล์ที่มีคอลัมน์ข้อความภาษาเยอรมัน", type=["csv", "xlsx"])
    if up:
        df_in = pd.read_csv(up) if up.name.endswith(".csv") else pd.read_excel(up)
        st.dataframe(df_in.head(), use_container_width=True)
        col = st.selectbox("เลือกคอลัมน์ข้อความ", df_in.columns)
        row = st.number_input("แถวที่ต้องการวิเคราะห์", 0, len(df_in) - 1, 0)
        text = str(df_in[col].iloc[int(row)])
        st.info(text[:500] + ("..." if len(text) > 500 else ""))

if st.button("✨ วิเคราะห์", type="primary", disabled=not text.strip()):
    if len(text) > 6000:
        st.warning("ข้อความยาวเกินไป ตัดเหลือ 6,000 ตัวอักษรแรก")
        text = text[:6000]
    with st.spinner("Gemini กำลังวิเคราะห์..."):
        try:
            st.session_state["result"] = analyze(text, level, n_vocab, n_cloze, model)
        except Exception as e:
            st.error(f"เกิดข้อผิดพลาด: {e}")

res = st.session_state.get("result")
if res:
    st.success(res.get("summary_th", ""))

    vocab = pd.DataFrame(res.get("vocab", []))
    grammar = pd.DataFrame(res.get("grammar_notes", []))
    cloze = pd.DataFrame(res.get("cloze", []))
    if not cloze.empty:
        cloze["options"] = cloze["options"].apply(lambda o: " / ".join(map(str, o)))

    vocab_cols = {
        "word": "คำในบท", "lemma": "รูปพจนานุกรม", "pos": "ชนิดคำ",
        "gender_or_conjugation": "เพศ/การผัน", "thai": "ไทย", "english": "English",
        "cefr": "ระดับ", "synonyms": "คำใกล้เคียง", "word_family": "ตระกูลคำ",
        "antonym": "คำตรงข้าม", "example_de": "ตัวอย่าง (DE)", "example_th": "ตัวอย่าง (TH)",
    }
    cloze_cols = {
        "sentence": "ประโยค", "options": "ตัวเลือก", "answer": "เฉลย",
        "explanation_th": "คำอธิบาย",
    }
    grammar_cols = {"point": "ประเด็น", "explanation_th": "อธิบาย", "evidence": "ตัวอย่างจากบท"}

    vocab = vocab.rename(columns=vocab_cols)
    cloze = cloze.rename(columns=cloze_cols)
    grammar = grammar.rename(columns=grammar_cols)

    tab1, tab2, tab3 = st.tabs(["📚 คำศัพท์", "📝 Cloze test", "🔎 ไวยากรณ์"])
    with tab1:
        if not vocab.empty:
            pos_filter = st.multiselect("กรองชนิดคำ", sorted(vocab["ชนิดคำ"].unique()))
            shown = vocab[vocab["ชนิดคำ"].isin(pos_filter)] if pos_filter else vocab
            st.dataframe(shown, use_container_width=True, hide_index=True)
    with tab2:
        show_answer = st.toggle("แสดงเฉลย", value=False)
        if not cloze.empty:
            view = cloze if show_answer else cloze[["ประโยค", "ตัวเลือก"]]
            st.dataframe(view, use_container_width=True, hide_index=True)
    with tab3:
        st.dataframe(grammar, use_container_width=True, hide_index=True)

    st.subheader("⬇️ ดาวน์โหลด")
    c1, c2 = st.columns(2)
    c1.download_button(
        "CSV (คำศัพท์)", vocab.to_csv(index=False).encode("utf-8-sig"),
        "german_vocab.csv", "text/csv",
    )
    c2.download_button(
        "Excel (ทุกตาราง)",
        to_excel({"Vocab": vocab, "Cloze": cloze, "Grammar": grammar}),
        "german_text_lab.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

st.divider()
st.caption(f"Made by {AUTHOR} · Powered by Google Gemini + Streamlit")
