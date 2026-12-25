# Lab Results Helper

**Track A: patient-facing.** Turns a new lab result into a short, clear message that a doctor approves before the patient sees it.

All patients, phone numbers and results are made up. This is a demo, not for medical use.

## Run it

You need Python 3.12 or newer (built on 3.14) and a free [Gemini API key](https://aistudio.google.com/apikey).

```
git clone https://github.com/DakshN0506/fabric-results.git
cd fabric-results
python -m venv .venv
.venv\Scripts\Activate.ps1          # Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # Mac or Linux: cp .env.example .env
streamlit run app.py
```

Add your key to `.env` before the last step. Then try **Alex** (a routine result: create the draft, approve it, open the Patient tab and ask a question) and **Sam** (a critical result, where the AI is skipped).

## Problem

Patients often see lab results online before their doctor has explained them, and a number with no context can be confusing or scary. Explaining them also takes doctors real time: in [one study of 1,275 primary care doctors](https://pmc.ncbi.nlm.nih.gov/articles/PMC8068414), inbox work took about an hour each workday, and test results were one of the two biggest parts of it. I also asked a doctor about daily frustrations, and explaining results to patients was on the list.

## Solution

The app drafts a message that says whether a result is above or below the usual range, whether it is improving, and why it matters. The doctor checks each sentence against its source, edits it, and approves it. The patient then sees the message, a chart of past results, and a chat for follow-up questions. Questions the AI should not answer go to the doctor, who can reply in the same chat. If a result is critical, no AI message is written, and the doctor is told to call.

## Technical approach

Python, Streamlit and Gemini. **Plain code decides what is dangerous. The AI only writes the words.**

1. `rules.py` labels each result, compares it with the last one, and spots emergency phrases.
2. `drafter.py` sends Gemini only the test results (see Privacy). Every sentence must cite the results it used.
3. `checker.py` blocks missing sources, wrong numbers and wrong directions, and flags risky wording for the doctor.
4. `chat.py` sends emergencies and medicine questions to a person, refuses unrelated questions, and checks every AI answer.
5. `app.py` is the doctor and patient screens.

I skipped a retrieval system (RAG) because one patient's record fits in a single prompt. **Mocked:** the patient records, sending the message, and notifying the care team. Chats and replies are not saved after a page refresh.

### Privacy

Health information should not be sent to an AI service without proper protection, so the app shares as little as it can.

| Sent to Gemini | Stays in the app |
|---|---|
| Test names, values and changes | Name, age and phone number |
| The approved message and the patient's chat question, with the patient's name, phone numbers and emails removed | Conditions and medicines |

This lowers the risk but does not remove it. Lab results are still health information, and a patient could type something personal that the filter misses.

## How I built with AI

I used Claude for research, planning, most of the code and testing, and Gemini inside the app. Claude helped most with turning the idea into small steps I could test one at a time.

**Where I had to correct it:** when I asked the chat "Is 7.2 good?", it sent the question to the doctor, which added work instead of saving it. The checker had read "higher than the usual range" as "went up". I had that fixed, and also pushed for clearer answers, a refusal for unrelated questions, and usage limits. More examples are in `notes.md`.

## Impact

I would measure doctor time per result message, how many drafts are approved without edits, how many follow-up questions still reach the doctor, and whether patients can correctly say what their result means. The main safety measure is how fast critical results lead to a call.

## Limitations and risks

- **The checker is not perfect.** It catches wrong numbers, not every wrong meaning. A doctor could also approve without reading closely.
- **No clinician reviews chat answers,** so it is the riskiest part. Emergency phrases are a fixed list and can miss unusual wording.
- **Only three tests are supported.** An unknown test causes an error. It should go to the doctor instead.
- **Before real use:** clinicians must approve the limits and medical facts, and test it in a supervised pilot. It would need logins, encryption, access logs, a HIPAA agreement with the AI provider, and a review of FDA rules and state AI laws. The free Gemini tier is only suitable for made-up data.

Critical potassium limits come from the [University of Chicago Medical Center list](https://edge.sitecorecloud.io/unichicagomc-81nbqnb3/media/pdfs/adult-pdfs/research/critical_value_list.pdf). Hospitals set their own.

## Next steps

In a real clinic, this would not be a separate app. New results would come from the health record system through FHIR (the standard way health systems share data), the doctor's screen would open inside that system, and the patient would read and reply in the patient portal.

With two more weeks, I would connect it to a public FHIR test server, test it with doctors and patients, let clinicians review chat answers, send unknown tests to the doctor, show trends over many results, and add more languages.

## Time spent

About **[FILL IN]** hours, including the recording and this README. Setup was extra.
