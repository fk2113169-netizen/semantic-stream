"""
SemanticStream — Test Client
==============================
Sends a realistic, verbose prompt to the local SemanticStream proxy
and prints the response.  Check the *server* terminal for the
cost-savings dashboard.

Usage:
    set GEMINI_API_KEY=your-key-here
    python test_client.py
"""

import os
import sys
import json

import requests

PROXY_URL = "http://localhost:8000/v1/chat/completions"

def main():
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        print("[!] GEMINI_API_KEY not set. Using a dummy key (expect a 401 from Gemini).")
        api_key = "test-dummy-key"

    # A deliberately verbose, filler-heavy prompt
    verbose_prompt = (
        "Hello! Can you please write a python function that calculates "
        "the Fibonacci sequence up to n terms? I would like you to make sure "
        "it handles edge cases. Thank you so much!"
    )

    payload = {
        "model": "gemini-2.0-flash",
        "messages": [
            {"role": "user", "content": verbose_prompt},
        ],
        "stream": False,
        "temperature": 0.7,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    print("=" * 60)
    print("  SemanticStream Test Client")
    print("=" * 60)
    print(f"\n[>] Sending verbose prompt ({len(verbose_prompt)} chars):\n")
    print(f'   "{verbose_prompt}"\n')
    print(f"[~] Target: {PROXY_URL}")
    print("-" * 60)

    try:
        resp = requests.post(PROXY_URL, json=payload, headers=headers, timeout=120)
    except requests.ConnectionError:
        print("\n[X] Connection refused -- is the SemanticStream server running?")
        print("   Start it with: python -m uvicorn main:app --host 0.0.0.0 --port 8000")
        sys.exit(1)

    print(f"\n[<] Response status: {resp.status_code}")
    print("-" * 60)

    try:
        data = resp.json()
        print(json.dumps(data, indent=2)[:2000])  # truncate for readability
    except Exception:
        print(resp.text[:2000])

    print("\n" + "=" * 60)
    print("[OK] Done! Check the SERVER terminal for the token savings dashboard.")
    print("=" * 60)


if __name__ == "__main__":
    main()
