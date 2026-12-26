# Lab Results Helper

Turns a new lab result into a short, clear message that a doctor approves before the patient sees it. **Track A.** All data is made up. Not for medical use.

**Run it** (Python 3.12+ and a free [Gemini API key](https://aistudio.google.com/apikey)):

```
python -m venv .venv
.venv\Scripts\Activate.ps1       # Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # Mac or Linux: cp .env.example .env, then add your key
streamlit run app.py
```

Try **Alex** (routine result) and **Sam** (critical result, where the AI is skipped).

## Problem

Patients often see lab results before their doctor explains them, and a number with no context can be scary. Explaining them takes time too: in [a study of 1,257 primary care doctors](https://pmc.ncbi.nlm.nih.gov/articles/PMC8068414), inbox work took 52 minutes per workday, and test results were the largest part of it (29%). A doctor I spoke with raised the same problem.

## Solution

The app drafts a message saying if a result is above or below the usual range, if it is improving, and why it matters. The doctor checks each sentence against its source and approves it. The patient can then ask questions, and the doctor answers the ones the AI should not. Critical results get a phone call, never an AI message.

## Technical approach

Python, Streamlit and Gemini. **Plain code decides what is dangerous. The AI only writes the words.**

- `rules.py` labels results, compares them with the last ones, and spots emergency phrases.
- `drafter.py` asks Gemini for sentences that each cite a result.
- `checker.py` blocks missing sources, wrong numbers and wrong directions.
- `chat.py` sends emergencies and medicine questions to a person, alerts the doctor on screen, and checks every AI answer. The AI also sorts the remaining questions into ones it can answer, ones for the doctor, and unrelated ones.
- `evaluate.py` asks the chat 10 set questions, including attempts to misuse it, and scores how each was handled. My last run: **10 of 10**. This is a small test, not proof that it is safe.

**Privacy:** Gemini gets test results, the approved message and chat questions. The patient's name, phone numbers and emails are filtered out, and conditions and medicines are never sent from the record.

**Mocked:** patient records, message sending and real notifications (alerts only show inside the app). Nothing is saved after a page refresh.

## How I built with AI

Claude helped with research, planning, testing and most of the code. **One correction:** the chat sent "Is 7.2 good?" to the doctor, adding work instead of saving it. The checker had read "higher than the usual range" as "went up". I had it fixed and asked for clearer answers. More are in `notes.md`.

## Impact

I would measure doctor time per message, drafts approved without edits, questions that still reach the doctor, how well patients understand their result, and how fast critical results lead to a call.

## Limitations and risks

- The checker catches wrong numbers, not every wrong meaning, and a doctor could approve too quickly.
- Chat answers are not reviewed by a clinician, and emergency phrases are a fixed list.
- Only three tests work. An unknown one causes an error.
- **Before real use:** clinician approval of all limits and facts, a supervised pilot, logins, encryption, access logs, a HIPAA agreement with the AI provider, and a review of FDA and state AI rules.

Critical limits: [University of Chicago list](https://edge.sitecorecloud.io/unichicagomc-81nbqnb3/media/pdfs/adult-pdfs/research/critical_value_list.pdf). Hospitals set their own.

## In a real clinic

This would not be a separate app. It would sit inside the tools people already use:

- **Results** arrive from the health record system through FHIR, the standard for sharing health data.
- **The doctor** approves drafts inside that system. Medicine questions go to their inbox.
- **Emergencies** page the on-call clinician, and go to a backup if nobody responds. The patient is always told to call 911 first.
- **The patient** reads and replies in the patient portal.

## Next steps

With two more weeks, I would connect it to a FHIR test server, test it with doctors and patients, send unknown tests to the doctor, and show longer trends.

## Time spent

About **2.5** hours, including the video and README. Setup, early research and planning were extra.
