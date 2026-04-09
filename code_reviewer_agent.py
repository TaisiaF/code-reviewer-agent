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


    for i in range(3):  # retry up to 3 times
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=full_prompt
            )

            print_token_usage(response)
            print("\n===== CODE REVIEW =====\n")
            print(response.text)
            break  # SUCCESS → exit loop

        except Exception as e:
            error_str = str(e)

            if "429" in error_str:
                print(f"Rate limit hit. Retrying... ({i+1}/3)")
                time.sleep(2)
            else:
                print(f"Error during generation: {error_str}")
                break

# ----------------------------
# 4. Promptfoo entry point
# ----------------------------
if __name__ == "__main__":
    if len(sys.argv) > 1:
        code_input = sys.argv[1]
    else:
        code_input = sys.stdin.read()

    run_code_review(code_input)