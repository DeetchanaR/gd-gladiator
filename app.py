import json, random
import streamlit as st
from llm import chat
from prompts import DEBATE_PROMPT, INTERVIEW_PROMPT, DIFFICULTY
from report import get_report

MAX_TURNS = 5
topics = json.load(open("topics.json", encoding="utf-8"))
ss = st.session_state

st.set_page_config(page_title="GD Gladiator")
st.title("GD Gladiator")
st.caption("Practice group discussions and stress interviews for campus placements")

# ---------- memory ----------
defaults = {"history": [], "active": False, "report": None,
            "system": "", "turns": 0, "mode": "", "hide_first": False}
for k, v in defaults.items():
    if k not in ss:
        ss[k] = v

# ---------- 1. setup screen ----------
if not ss.active and ss.report is None:
    mode = st.radio("Mode", ["Debate (opposite side)", "Stress Interview"])
    difficulty = st.select_slider("Difficulty", list(DIFFICULTY), value="Realistic")

    if mode.startswith("Debate"):
        topic = st.selectbox("Topic", topics["gd_topics"])
        stance = st.radio("Your stance", ["For", "Against"], horizontal=True)

    if st.button("Start session"):
        ss.mode = mode
        if mode.startswith("Debate"):
            opposite = "Against" if stance == "For" else "For"
            ss.system = (DEBATE_PROMPT
                         + f"\n\nTopic: {topic}\nStudent's stance: {stance}"
                         + f"\nYou argue: {opposite}\n{DIFFICULTY[difficulty]}")
            ss.hide_first = False
        else:
            qs = random.sample(topics["interview_questions"], 5)
            ss.system = (INTERVIEW_PROMPT.format(questions="\n".join(qs))
                         + "\n" + DIFFICULTY[difficulty])
            ss.history = [{"role": "user", "content": "I am ready. Please begin."}]
            ss.hide_first = True
            with st.spinner("Interviewer is joining..."):
                reply = chat(ss.system, ss.history)
            ss.history.append({"role": "assistant", "content": reply})
        ss.active = True
        ss.turns = 0
        st.rerun()

# ---------- 2. chat screen ----------
if ss.active:
    st.progress(min(ss.turns / MAX_TURNS, 1.0), text=f"Turn {ss.turns} of {MAX_TURNS}")
    if ss.mode.startswith("Debate") and not ss.history:
        st.info("Type your opening argument below to begin.")

    shown = ss.history[1:] if ss.hide_first else ss.history
    for m in shown:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if ss.turns < MAX_TURNS:
        user_input = st.chat_input("Your response...")
        if user_input:
            ss.history.append({"role": "user", "content": user_input})
            ss.turns += 1
            with st.spinner("Thinking..."):
                reply = chat(ss.system, ss.history)
            ss.history.append({"role": "assistant", "content": reply})
            st.rerun()
    else:
        st.success("Session complete! Get your report card below.")

    if ss.turns >= 1 and st.button("Get my report card"):
        with st.spinner("Evaluating your performance..."):
            ss.report = get_report(ss.history)
        ss.active = False
        st.rerun()

# ---------- 3. report screen ----------
if ss.report is not None:
    r = ss.report
    st.header("Your report card")
    cols = st.columns(4)
    for col, key in zip(cols, ["content", "clarity", "logic", "confidence"]):
        col.metric(key.title(), f"{r.get(key, 0)}/10")

    st.subheader("Strengths")
    for s in r.get("strengths", []):
        st.write("- " + str(s))
    st.subheader("What to improve")
    for s in r.get("improvements", []):
        st.write("- " + str(s))
    if r.get("fallacies_spotted"):
        st.subheader("Logical fallacies spotted")
        for s in r["fallacies_spotted"]:
            st.write("- " + str(s))
    st.subheader("Model answer")
    st.info(r.get("model_answer", ""))

    if st.button("Start a new session"):
        for k in list(ss.keys()):
            del ss[k]
        st.rerun()