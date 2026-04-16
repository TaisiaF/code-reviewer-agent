import os
import sys
import json
import time  # <-- make sure this is at top of file
from dotenv import load_dotenv
from google import genai

# ----------------------------
# 1. Load API Key
# ----------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("Missing GEMINI_API_KEY or GOOGLE_API_KEY")

client = genai.Client(api_key=api_key)

# ----------------------------
# 2. Token tracking helper
# ----------------------------
def print_token_usage(response):
    try:
        usage = response.usage_metadata
        if usage:
            print(f"[TOKENS] input={usage.prompt_token_count}, output={usage.candidates_token_count}")
    except:
        pass

# ----------------------------
# 3. Main Agent Logic
# ----------------------------
def run_code_review(prompt: str):
    system_prompt = """
You are a senior Code Review Assistant.

Your job:
- Detect bugs
- Detect security issues
- Detect performance problems
- Suggest concrete fixes with code examples

Always respond in this structure:
1. Issues
2. Why it's a problem
3. Fix (with code)
"""

    full_prompt = system_prompt + "\n\nCODE:\n" + prompt


import random

def run_code_review(prompt: str):
    system_prompt = """
You are a senior Code Review Assistant.

Your job:
- Detect bugs
- Detect security issues
- Detect performance problems
- Suggest concrete fixes with code examples

Always respond in this structure:
1. Issues
2. Why it's a problem
3. Fix (with code)
"""

    full_prompt = system_prompt + "\n\nCODE:\n" + prompt

    max_retries = 3

    for i in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-flash-lite-latest",
                contents=full_prompt
            )

            print_token_usage(response)
            print("\n===== CODE REVIEW =====\n")
            print(response.text)
            return  # success

        except Exception as e:
            error_str = str(e)

            # ---- HANDLE RATE LIMIT ----
            if "429" in error_str:

                print(f"[Retry {i+1}/{max_retries}] Rate limit hit.")

                time.sleep(15)
                continue

            # ---- HANDLE MODEL / CONFIG ERRORS ----
            elif "404" in error_str:
                print("Model not found. Check model name.")
                break

            # ---- OTHER ERRORS ----
            else:
                print(f"Unexpected error: {error_str}")
                break

    print("❌ Failed after retries. You may be hard rate-limited.")

# ----------------------------
# 4. Promptfoo entry point
# ----------------------------
if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_path = sys.argv[1]

        with open(file_path, "r", encoding="utf-8") as f:
            code_input = f.read()
    else:
        # 🔥 Built-in test code (auto runs if no input provided)
        code_input = """
def add(a, b)
    return a + b

user_input = input("Enter command: ")
eval(user_input)
"""

    run_code_review(code_input)