import requests
import json
import os

# ── MODEL PREFERENCE ORDER ─────────────────────────────────────────
# Tries models in order; uses the first one available on your machine.
# Run:  ollama pull llama3.2:3b   (fast, low RAM, good enough)
#       ollama pull mistral        (better quality, needs ~5 GB RAM)
#       ollama pull llama3:8b      (best quality, needs ~8 GB RAM)
PREFERRED_MODELS = ["mistral", "llama3:8b", "llama3.2:3b", "llama2"]

OLLAMA_BASE_URL = os.getenv("OLLAMA_HOST", "http://localhost:11434")
PROMPT_FILE     = os.path.join(os.path.dirname(__file__), "..", "prompt.txt")


def _get_available_model() -> str:
    """Returns the first available Ollama model from the preference list."""
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if resp.status_code == 200:
            available = {m["name"].split(":")[0] for m in resp.json().get("models", [])}
            for model in PREFERRED_MODELS:
                base = model.split(":")[0]
                if base in available:
                    return model
    except Exception:
        pass
    return PREFERRED_MODELS[-1]   # fallback to last in list


def _load_prompt_rules() -> str:
    """Loads the CA rules from prompt.txt. Returns a safe default if missing."""
    try:
        with open(PROMPT_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return (
            "You are an expert Indian Chartered Accountant. "
            "Explain the tax data clearly and concisely. "
            "Suggest practical investments. Do not recalculate; use only the provided numbers."
        )


def generate_explanation(tax_json: dict, user_profile: dict, stream: bool = False) -> str:
    """
    Calls Ollama to generate a personalised CA-style tax explanation.

    Args:
        tax_json     : Output dict from compare_tax_regimes()
        user_profile : { risk_profile: str, monthly_surplus: float }
        stream       : If True, prints tokens as they arrive (terminal use).
                       Returns the full assembled string either way.

    Returns:
        Full explanation string, or an error message if Ollama is unavailable.
    """
    model  = _get_available_model()
    rules  = _load_prompt_rules()

    # ── PROMPT CONSTRUCTION ────────────────────────────────────────
    # We structure the prompt to force section-based output so the
    # Streamlit UI can render it cleanly.
    prompt = f"""{rules}

--- TAX DATA (do NOT recalculate, use exact numbers below) ---
{json.dumps(tax_json, indent=2)}

--- USER PROFILE ---
Risk Profile    : {user_profile.get('risk_profile', 'Medium')}
Monthly Surplus : ₹{user_profile.get('monthly_surplus', 10000):,.0f}

--- OUTPUT FORMAT (follow exactly) ---
Please structure your response with these four sections:

## 1. Regime Recommendation
[Which regime wins and exactly why — use the numbers]

## 2. Tax Calculation Walkthrough
[Step-by-step: Gross → Exemptions → Deductions → Taxable → Tax]

## 3. Missed Deductions & Overpayment
[For each missed deduction: what it is, how much to invest, tax saved]

## 4. Investment Action Plan
[Based on risk profile '{user_profile.get('risk_profile', 'Medium')}' and ₹{user_profile.get('monthly_surplus', 10000):,.0f}/month surplus:
 - Where to invest (specific funds/schemes)
 - How much per month
 - Before vs After tax comparison]
"""

    # ── API CALL ───────────────────────────────────────────────────
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": stream,
        "options": {
            "temperature": 0.3,      # Low temp = factual, consistent
            "num_predict": 1024,     # ~600-800 words output
        },
    }

    try:
        if stream:
            return _stream_response(payload)
        else:
            return _blocking_response(payload)

    except requests.exceptions.Timeout:
        return (
            "⏳ Ollama is taking too long. "
            "Make sure Ollama is running (`ollama serve`) and the model is pulled. "
            f"Model attempted: {model}"
        )
    except requests.exceptions.ConnectionError:
        return (
            "❌ Cannot connect to Ollama. "
            "Start it with: `ollama serve`  then  `ollama pull llama3.2:3b`"
        )
    except Exception as e:
        return f"⚠️ Unexpected error: {str(e)}"


def _blocking_response(payload: dict) -> str:
    """Standard blocking call — waits for full response."""
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json=payload,
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json().get("response", "No response received from model.")


def _stream_response(payload: dict) -> str:
    """
    Streaming call — prints each token as it arrives.
    Returns the fully assembled string.
    Useful for terminal testing; Streamlit should use st.write_stream instead.
    """
    assembled = []
    with requests.post(
        f"{OLLAMA_BASE_URL}/api/generate",
        json=payload,
        stream=True,
        timeout=180,
    ) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if line:
                chunk = json.loads(line).get("response", "")
                assembled.append(chunk)
                print(chunk, end="", flush=True)
    print()   # newline after streaming
    return "".join(assembled)
