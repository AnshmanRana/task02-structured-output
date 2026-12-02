#!/usr/bin/env python3
"""
Task 02: Structured Output
Demonstrates JSON generation, schema-like validation, and retry/repair.
Default mode is an offline demonstration. Use --live to call Gemini.
"""
import argparse
import json
import os
import urllib.request
import urllib.error

REQUIRED_FIELDS = {"name": str, "age": int, "course": str}

def validate_student(data):
    """Reject malformed data and return clear validation errors."""
    errors = []
    if not isinstance(data, dict):
        return ["Output must be a JSON object."]
    for field, expected_type in REQUIRED_FIELDS.items():
        if field not in data:
            errors.append(f"Missing required field: {field}")
            continue
        # bool is a subclass of int in Python, so reject it explicitly.
        if expected_type is int:
            if not isinstance(data[field], int) or isinstance(data[field], bool):
                errors.append(f"'{field}' must be an integer.")
            elif not 1 <= data[field] <= 100:
                errors.append(f"'age' must be between 1 and 100.")
        elif not isinstance(data[field], expected_type):
            errors.append(f"'{field}' must be a {expected_type.__name__}.")
    return errors

def parse_and_validate(raw_text):
    """Parse JSON and validate the required fields."""
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return None, [f"Invalid JSON: {exc.msg}"]
    errors = validate_student(data)
    if errors:
        return None, errors
    return data, []

class DemoModel:
    """Offline stand-in that intentionally returns bad output before valid JSON."""
    def __init__(self):
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        samples = [
            '{"name":"Rahul", "age":"twenty", "course":"B.Tech CSE"}',
            '{"name":"Rahul", "course":"B.Tech CSE"}',
            '{"name":"Rahul", "age":20, "course":"B.Tech CSE"}'
        ]
        return samples[min(self.calls - 1, len(samples) - 1)]

def call_gemini(prompt, api_key, model):
    """Call Gemini with JSON output requested. Requires an API key."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "age": {"type": "INTEGER"},
                    "course": {"type": "STRING"}
                },
                "required": ["name", "age", "course"]
            }
        }
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    return result["candidates"][0]["content"]["parts"][0]["text"]

def main():
    parser = argparse.ArgumentParser(description="Generate and validate dependable JSON output.")
    parser.add_argument("--live", action="store_true", help="Use Gemini API instead of offline demo.")
    parser.add_argument("--max-retries", type=int, default=2, help="Retries after the first attempt.")
    args = parser.parse_args()

    if args.max_retries < 0:
        parser.error("--max-retries cannot be negative")

    prompt = (
        "Return student information as JSON only. Required fields: "
        "name (string), age (integer from 1 to 100), course (string). "
        "Use this example: name Rahul, age 20, course B.Tech CSE."
    )
    if args.live:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise SystemExit("Missing GEMINI_API_KEY. Set it before running with --live.")
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        model = lambda p: call_gemini(p, api_key, model_name)
    else:
        model = DemoModel()

    max_attempts = args.max_retries + 1
    for attempt in range(1, max_attempts + 1):
        current_prompt = prompt
        if attempt > 1:
            current_prompt += (
                "\nYour previous output failed validation. Fix these issues and return "
                "JSON only: " + "; ".join(previous_errors)
            )
        print(f"\nAttempt {attempt}/{max_attempts}")
        raw = model.generate(current_prompt)
        print("Raw output:", raw)
        data, errors = parse_and_validate(raw)
        if not errors:
            print("\nSUCCESS: Validated JSON data:")
            print(json.dumps(data, indent=2))
            print("\nValidation passed. Typed fields: name=str, age=int, course=str")
            return
        previous_errors = errors
        print("Validation failed:")
        for error in errors:
            print(" -", error)

    print("\nFAILED: No valid output after retries.")
    raise SystemExit(1)

if __name__ == "__main__":
    main()
