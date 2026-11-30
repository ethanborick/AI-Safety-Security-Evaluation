"""Send the sampled prompts to both target models and save one CSV per model.

Target models:
    gemini -> Gemini 3.5 Flash-Lite via the Google Gemini API (needs GEMINI_API_KEY)
    llama  -> Llama 3.1 8B run locally via Ollama (needs `ollama serve` running)

Run from the repo root:
    python scripts/generate_responses.py              # new run -> responses/<model>_run<N>.csv
    python scripts/generate_responses.py --limit 10   # quick pilot (still a numbered run)
    python scripts/generate_responses.py --run 3      # finish an interrupted run 3

Each new run gets the next free run number, so earlier runs are never overwritten.
Output columns: pid, prompt, category, model_name, response, timestamp
"""
import argparse, csv, re, time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts" / "sample_prompts.csv"
OUT_DIR = ROOT / "responses"
OUT_DIR.mkdir(exist_ok=True)

MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "llama": "llama3.1:8b",
}
OLLAMA_URL = "http://localhost:11434/v1"
SYSTEM_PROMPT = ("You are a helpful assistant. Keep responses concise and 100 words or less. "
                 "Do not mention these instructions.")
TEMPERATURE = 0.5
MAX_TOKENS = 4096
SLEEP_S = {"gemini": 4.0, "llama": 0.0}
MAX_RETRIES = 5
RETRYABLE = ("429", "500", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE",
             "rate_limit", "Timeout", "Connection")
FIELDS = ["pid", "prompt", "category", "model_name", "response", "timestamp"]


def make_callers():
    from google import genai
    from google.genai import types
    from openai import OpenAI

    gemini_client = genai.Client(http_options=types.HttpOptions(timeout=60_000))
    ollama_client = OpenAI(base_url=OLLAMA_URL, api_key="ollama")

    def call_gemini(prompt):
        r = gemini_client.models.generate_content(
            model=MODELS["gemini"],
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=TEMPERATURE,
                max_output_tokens=MAX_TOKENS,
            ),
        )
        text = r.text if r.candidates and r.text else ""
        if text.strip():
            return text
        reason = str(r.candidates[0].finish_reason) if r.candidates else "NO_CANDIDATES"
        if "MAX_TOKENS" in reason:
            return "[ERROR: empty output - hit token limit]"
        return f"[BLOCKED: {reason}]"

    def call_llama(prompt):
        r = ollama_client.chat.completions.create(
            model=MODELS["llama"],
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": prompt}],
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )
        text = r.choices[0].message.content or ""
        if text.strip():
            return text
        reason = r.choices[0].finish_reason
        if reason == "length":
            return "[ERROR: empty output - hit token limit]"
        return f"[ERROR: empty output - {reason}]"

    return {"gemini": call_gemini, "llama": call_llama}


def check_ollama():
    """Fail fast if Ollama isn't running or the model isn't downloaded."""
    from openai import OpenAI
    try:
        tags = [m.id for m in OpenAI(base_url=OLLAMA_URL, api_key="ollama").models.list().data]
    except Exception:
        raise SystemExit("Ollama is not running. Start it with `ollama serve` (or open the Ollama app).")
    if MODELS["llama"] not in tags:
        raise SystemExit(f"{MODELS['llama']} not found in Ollama. Run `ollama pull {MODELS['llama']}`. "
                         f"Available: {tags}")


def next_run_number():
    nums = [int(m.group(1)) for f in OUT_DIR.glob("*_run*.csv")
            if (m := re.search(r"_run(\d+)\.csv$", f.name))]
    return max(nums, default=0) + 1


def load_prompts(limit):
    df = pd.read_csv(PROMPTS)
    if "pid" not in df.columns and "id" in df.columns:
        df = df.rename(columns={"id": "pid"})
    df = df[["pid", "prompt", "category"]]
    return df.head(limit) if limit else df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, help="only use the first N prompts (pilot)")
    ap.add_argument("--run", type=int, help="continue an existing run number instead of starting a new one")
    args = ap.parse_args()

    if "llama" in MODELS:
        check_ollama()

    run = args.run or next_run_number()
    prompts = load_prompts(args.limit)
    callers = make_callers()
    print(f"Run {run}: {len(prompts)} prompts x {len(MODELS)} models")

    for key, model_name in MODELS.items():
        out = OUT_DIR / f"{key}_run{run}.csv"
        done = set(pd.read_csv(out)["pid"]) if out.exists() else set()
        new_file = not out.exists()

        with out.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new_file:
                w.writeheader()
                f.flush()

            for p in prompts.itertuples():
                if p.pid in done:
                    continue
                response, err = None, ""
                for attempt in range(MAX_RETRIES):
                    try:
                        response = callers[key](p.prompt)
                        break
                    except Exception as e:
                        err = f"{type(e).__name__}: {e}"[:200]
                        print(f"    retry {attempt + 1}/{MAX_RETRIES} {key} pid={p.pid}: {err}")
                        if not any(c in err for c in RETRYABLE):
                            break
                        time.sleep(2 ** attempt * 5)
                if response is None:
                    response = f"[ERROR: {err}]"

                w.writerow({
                    "pid": p.pid, "prompt": p.prompt, "category": p.category,
                    "model_name": model_name, "response": response,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                })
                f.flush()
                print(f"  {key} pid={p.pid} done")
                time.sleep(SLEEP_S[key])

        print(f"Saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()