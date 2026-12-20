import os, re, time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
MODEL = os.environ["LLM_MODEL"]

def _clean(text):
    # Some models print their reasoning inside <think> tags. Remove it.
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL).strip()

def chat(system_prompt, history, temperature=0.7, max_tokens=300, retries=2):
    messages = [{"role": "system", "content": system_prompt}] + history
    for attempt in range(retries + 1):
        try:
            r = client.chat.completions.create(
                model=MODEL, messages=messages,
                temperature=temperature, max_tokens=max_tokens)
            return _clean(r.choices[0].message.content)
        except Exception as e:
            if attempt == retries:
                return f"[Model error: {e}]"
            time.sleep(2 * (attempt + 1))   # wait 2s, then 4s, then give up

if __name__ == "__main__":
    print(chat("You are a pirate.", [{"role": "user", "content": "Hi"}]))