import json
from llm import chat
from prompts import REPORT_PROMPT

EMPTY = {"content": 0, "clarity": 0, "logic": 0, "confidence": 0,
         "strengths": ["The report could not be generated. Please try again."],
         "improvements": [], "fallacies_spotted": [], "model_answer": ""}

def get_report(history):
    transcript = "\n".join(
        f"{'STUDENT' if m['role'] == 'user' else 'BOT'}: {m['content']}"
        for m in history)
    for _ in range(2):                       # try twice
        raw = chat(REPORT_PROMPT,
                   [{"role": "user", "content": transcript}],
                   temperature=0.1, max_tokens=700)
        try:
            start, end = raw.find("{"), raw.rfind("}") + 1
            return json.loads(raw[start:end])
        except Exception:
            continue
    return EMPTY