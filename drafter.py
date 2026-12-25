import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

from rules import TEST_INFO, classify, compare_to_last, describe_position, describe_trend

load_dotenv()

RULES = """You write short lab result messages for patients. A doctor reviews every message.

Rules:
- Write 3 to 5 short sentences in plain words, at a grade 6 reading level.
- Speak to the patient as "you". Do not add a greeting or a sign-off.
- Only use numbers that appear in the data below.
- For each new result, say what the test measures, if it is above, below or in the usual range,
  and if the change is an improvement.
- Never say what caused a change.
- Never give a diagnosis, and never suggest starting, stopping or changing a medicine.
- For every sentence, list the ids of the results it is about in cited_ids.
- If a sentence describes a change, cite both the old id and the new id.
"""


class Sentence(BaseModel):
    text: str
    cited_ids: list[str]


class Draft(BaseModel):
    sentences: list[Sentence]


def collect_facts(record):
    """Collect only the test results. No name, age, phone, conditions or medicines."""
    new_results = []
    for result in record["results"]:
        if result["is_new"]:
            new_results.append({
                "id": result["id"],
                "test": result["test"],
                "value": result["value"],
                "unit": result["unit"],
                "position": describe_position(result),
                "trend": describe_trend(result, record["results"]),
                "about_this_test": TEST_INFO[result["test"]],
                "change": compare_to_last(result, record["results"]),
            })

    return json.dumps({"new_results": new_results}, indent=2)


def build_prompt(record):
    """Join the rules and the facts into one message for the AI."""
    return RULES + "\nData:\n" + collect_facts(record)


def ask_gemini(prompt, answer_format):
    """Try the main model, then the backup. Return None if both fail."""
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options=types.HttpOptions(timeout=30000),  # 30 seconds
    )

    for model in [os.getenv("MODEL_NAME"), os.getenv("BACKUP_MODEL")]:
        for attempt in range(2):
            try:
                reply = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=answer_format,
                    ),
                )
                if reply.parsed:
                    return reply.parsed
            except Exception as error:
                print(model, "failed:", error)
            time.sleep(2)
    return None


def create_draft(record):
    """Return a status and, if it is safe, an AI draft."""
    for result in record["results"]:
        if result["is_new"] and classify(result) == "critical":
            return {"status": "critical", "draft": None}

    draft = ask_gemini(build_prompt(record), Draft)
    if draft is None:
        return {"status": "failed", "draft": None}
    return {"status": "ok", "draft": draft}
