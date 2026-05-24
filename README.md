# Semantic-Stream: Intent-to-Protocol Token Squeezer

A lightweight, stateless local compiler that intercepts verbose natural language prompts and distills them into hyper-dense machine-readable protocol tags (`[act:gen] [py]`). Designed to save developers 60-80% on LLM API bandwidth costs by structurally eradicating conversational filler.

## Features
- **Stateless Local Compiler:** Operates completely client-side (or on a lightweight edge proxy) using deterministic regex and keyword extraction.
- **Zero-API-Cost Architecture:** No external LLM is required for compression, making it completely free to execute.
- **Cinematic Dark UI:** A premium, high-contrast telemetry dashboard optimized for modern developer aesthetics.

## How it Works

**Before (Raw Fluff Prompt):**
> "hey bud i want to make a software using python, backend in java frontend in python, the software is a online calculator"

**After (Compiled Protocol String):**
> `[act:gen] [py] [java] tgt: online calculator`

## Usage
1. Clone the repository.
2. Install requirements (`pip install -r requirements.txt`).
3. Run the fastAPI server via uvicorn: `uvicorn api.index:app --reload`.
4. Open the dashboard.
5. Paste your request, compress it, and use the one-click **📋 Copy to Clipboard** button to paste it directly into Claude or ChatGPT!
