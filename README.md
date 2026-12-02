# Task 02 — Structured Output

## Goal
Ask a model for JSON and validate it before the program relies on the data. If the output is malformed or does not match the required fields and data types, the program rejects it and retries with the validation errors.

## Requirements
- Python 3.9 or newer
- No packages required for offline demonstration
- Optional Gemini API key for live model mode

## Run the offline demo
1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:
   ```bash
   python structured_output.py
   ```
The demo intentionally produces invalid outputs first (wrong type and missing field), then valid JSON, so you can see validation and retry working.

## Run with a live Gemini model (optional)
1. Get a Gemini API key from Google AI Studio.
2. Set the environment variable `GEMINI_API_KEY` (do not paste the key into this file or upload it to GitHub).
   - Windows PowerShell:
     ```powershell
     $env:GEMINI_API_KEY="YOUR_API_KEY"
     ```
   - macOS/Linux:
     ```bash
     export GEMINI_API_KEY="YOUR_API_KEY"
     ```
3. Run:
   ```bash
   python structured_output.py --live
   ```
Optional: change the model by setting `GEMINI_MODEL`.

## What the program checks
- `name`: required string
- `age`: required integer from 1 to 100
- `course`: required string
- JSON syntax must be valid
- Missing fields and incorrect data types are rejected

## Retry / repair
The program retries up to two times by default (three attempts total). On retries, it adds the validation errors to the prompt so the model can correct its output. Change the retry count with `--max-retries`.

## Design decision
An offline demo is included so reviewers can run and observe validation and retry without an API key. Live mode is optional and calls Gemini with JSON output requested; local validation is still performed before accepting the response.
