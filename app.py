import json

import pandas as pd
import streamlit as st

from chat import answer_question
from checker import create_checked_draft
from rules import classify, compare_to_last

PATIENTS = {
    "Alex Rivera": "data/patient_a.json",
    "Sam Okafor": "data/patient_b.json",
}
CLINIC_PHONE = "416-555-0100"
MAX_QUESTIONS = 15
COLORS = {"normal": "green", "abnormal": "orange", "critical": "red"}


def load_record(name):
    """Open one patient's file."""
    with open(PATIENTS[name], encoding="utf-8") as file:
        return json.load(file)


def is_critical(record):
    """True if any new result is critical."""
    return any(r["is_new"] and classify(r) == "critical" for r in record["results"])


def show_results(record):
    """Show each new result with its label and the change since last time."""
    new_results = [r for r in record["results"] if r["is_new"]]
    for column, result in zip(st.columns(len(new_results)), new_results):
        status = classify(result)
        change = compare_to_last(result, record["results"])
        with column.container(border=True):
            st.markdown("**" + result["test"] + "**")
            st.markdown("### " + str(result["value"]) + " " + result["unit"])
            st.badge(status, color=COLORS[status])
            if change:
                st.caption(
                    f"Last time: {change['old_value']} ({change['months']} months ago)")


def show_draft_with_sources(draft, record):
    """Show each AI sentence with the results it is based on."""
    results = {r["id"]: r for r in record["results"]}
    for sentence in draft.sentences:
        st.write(sentence.text)
        sources = [results[i] for i in sentence.cited_ids]
        st.caption("Source: " + ", ".join(
            f"{r['test']} {r['value']} {r['unit']} on {r['date']}" for r in sources
        ))


def call_box(name, record):
    """Let the doctor call the patient and record what happened."""
    if st.session_state.calls.get(name) == "reached":
        st.success("Call done. You spoke with " + name + ".")
        return

    phone = record["patient"]["phone"]
    with st.container(border=True):
        st.markdown("**Call " + name + "**")
        st.link_button("Call " + phone, "tel:+1" +
                       phone.replace("-", ""), type="primary")
        if st.session_state.calls.get(name) == "no answer":
            st.warning("No answer last time. Please try again.")

        reached, no_answer = st.columns(2)
        if reached.button("I spoke with the patient"):
            st.session_state.calls[name] = "reached"
            st.rerun()
        if no_answer.button("No answer"):
            st.session_state.calls[name] = "no answer"
            st.rerun()


def show_waiting_questions(name, record):
    """Show questions the AI did not answer, and let the doctor reply."""
    waiting = [
        item for item in st.session_state.chats.get(name, [])
        if item["kind"] in ("emergency", "handoff") and "reply" not in item
    ]
    if not waiting:
        return

    medicines = [f"{m['name']} (since {m['start']})" for m in record["medications"]]
    st.caption("Current medicines: " + ", ".join(medicines))

    for item in waiting:
        if item["kind"] == "emergency":
            st.error("Possible emergency: " + item["question"])
            st.write("Call " + name + " now: " + record["patient"]["phone"])
        else:
            st.warning("Question for you: " + item["question"])

        with st.form("reply_" + name + "_" + str(item["number"])):
            reply = st.text_area("Your reply to " + name)
            if st.form_submit_button("Send reply") and reply.strip():
                item["reply"] = reply.strip()
                st.rerun()


def doctor_screen(name, record):
    st.subheader("New results for " + name)
    show_results(record)

    if is_critical(record):
        if st.session_state.calls.get(name) != "reached":
            st.error(
                "Critical result. No AI message was written. Call this patient now.")
        call_box(name, record)
        return

    if name in st.session_state.approved:
        st.success("Message approved and sent to the patient.")
        show_waiting_questions(name, record)
        return
    if name in st.session_state.calls:
        call_box(name, record)
        return

    if name not in st.session_state.drafts:
        if st.button("Create draft", type="primary"):
            with st.spinner("Writing and checking the draft..."):
                st.session_state.drafts[name] = create_checked_draft(record)
            st.rerun()
        return

    answer = st.session_state.drafts[name]
    if answer["status"] == "ok":
        with st.expander("Check the AI draft against its sources", expanded=True):
            show_draft_with_sources(answer["draft"], record)
        for warning in answer["warnings"]:
            st.warning(warning)
        starting_text = " ".join(s.text for s in answer["draft"].sentences)
    else:
        st.warning("Draft unavailable. Please write this message yourself.")
        starting_text = ""

    message = st.text_area(
        "Message to the patient (you can edit it)", starting_text, height=160)

    approve, call = st.columns(2)
    if approve.button("Approve and send", type="primary", disabled=not message.strip()):
        st.session_state.approved[name] = {
            "text": message, "ai": answer["status"] == "ok"}
        st.rerun()
    if call.button("Call patient instead"):
        st.session_state.calls[name] = "needed"
        st.rerun()


def show_history(record):
    """Draw one small chart per test, from oldest to newest."""
    tests = sorted({r["test"] for r in record["results"]})
    for column, test in zip(st.columns(len(tests)), tests):
        rows = sorted(
            (r for r in record["results"] if r["test"] == test), key=lambda r: r["date"])
        chart = pd.DataFrame({
            "Date": [r["date"] for r in rows],
            test: [r["value"] for r in rows],
        })
        column.markdown("**" + test + "** (" + rows[0]["unit"] + ")")
        column.bar_chart(chart, x="Date", y=test, height=220)


def chat_box(name, record):
    """Let the patient ask about their results."""
    st.markdown("**Ask about your results**")
    st.caption(
        "Answers are written by AI and not checked by a clinician. "
        "To reach your care team, call " + CLINIC_PHONE + ". In an emergency, call 911."
    )
    st.caption(
        "Privacy: the AI sees your test results, your doctor's message and your question. "
        "We remove your name and phone number. Please don't type other personal details."
    )
    history = st.session_state.chats.setdefault(name, [])
    for item in history:
        st.chat_message("user").write(item["question"])
        with st.chat_message("assistant"):
            if item["kind"] == "emergency":
                st.error(item["text"])
            else:
                st.write(item["text"])
        if "reply" in item:
            with st.chat_message("doctor", avatar="\U0001FA7A"):
                st.write(item["reply"])
                st.caption("Reply from your doctor")

    if len(history) >= MAX_QUESTIONS:
        st.info("You have reached the question limit. Please call your care team.")
        return

    question = st.chat_input("Type a question about these results", max_chars=300)
    if question:
        with st.spinner("Checking..."):
            reply = answer_question(
                question, record, st.session_state.approved[name]["text"])
        history.append({"number": len(history), "question": question, **reply})
        st.rerun()


def patient_screen(name, record):
    st.subheader("Your test results")
    call = st.session_state.calls.get(name)

    if call == "reached":
        st.success("Your clinic has spoken with you about these results.")
    elif is_critical(record):
        st.error(
            "Your clinic needs to talk with you about your results today. Please keep your phone close.")
        st.write(
            "If you have chest pain, trouble breathing, or feel faint, call 911 now.")
    elif call:
        st.info("Your clinic will call you to talk about your results.")
    elif name in st.session_state.approved:
        message = st.session_state.approved[name]
        with st.container(border=True):
            st.write("Hi " + name.split()[0] + ",")
            st.write(message["text"])
            if message["ai"]:
                st.caption(
                    "Drafted with AI. Reviewed and approved by your doctor.")
            else:
                st.caption("Written by your doctor.")
        show_history(record)
        chat_box(name, record)
    else:
        st.info("Your doctor is reviewing your results. You will get a message soon.")


st.set_page_config(page_title="Lab results helper", layout="wide")
st.title("Lab results helper")
st.caption("Demo with made-up patients. Not for real medical use.")

for key in ["drafts", "approved", "calls", "chats"]:
    if key not in st.session_state:
        st.session_state[key] = {}

name = st.selectbox("Patient", list(PATIENTS))
record = load_record(name)

doctor_tab, patient_tab = st.tabs(["Doctor", "Patient"])
with doctor_tab:
    doctor_screen(name, record)
with patient_tab:
    patient_screen(name, record)
