"""
SemanticStream — FastAPI Semantic Compression Utility
====================================================
A standalone prompt compression utility.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from .protocol_mapper import compile
from .logger import log_savings

app = FastAPI(
    title="SemanticStream",
    description="Semantic compression utility",
    version="0.1.0",
)

html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SemanticStream | Prompt Compression Utility</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap');
        
        :root {
            --bg-color: #050505;
            --surface: #0a0a0a;
            --primary: #f0f0f0;
            --accent: #4ade80;
            --border: #111111;
            --text-main: #a3a3a3;
            --text-muted: #555555;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            line-height: 1.6;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(255, 255, 255, 0.03) 0%, transparent 50%),
                radial-gradient(circle at 85% 30%, rgba(74, 222, 128, 0.04) 0%, transparent 50%);
        }

        .container { max-width: 1000px; margin: 0 auto; padding: 4rem 2rem; width: 100%; }

        header { text-align: center; margin-bottom: 4rem; animation: fadeInDown 1s ease-out; }

        .badge {
            display: inline-block; padding: 0.4rem 1rem;
            background: rgba(74, 222, 128, 0.1); color: var(--accent);
            border: 1px solid rgba(74, 222, 128, 0.2); border-radius: 50px;
            font-size: 0.85rem; font-weight: 600; letter-spacing: 1px;
            text-transform: uppercase; margin-bottom: 1.5rem;
        }

        h1 {
            font-size: clamp(2.5rem, 5vw, 4rem); font-weight: 800; letter-spacing: -0.05em;
            line-height: 1.1; margin-bottom: 1rem;
            background: linear-gradient(180deg, #ffffff 0%, #a0a0a0 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }

        .subtitle { font-size: 1.1rem; color: var(--text-muted); max-width: 600px; margin: 0 auto; }

        .dashboard { display: grid; grid-template-columns: 1fr; gap: 2rem; animation: fadeInUp 1s ease-out 0.2s both; }
        @media (min-width: 768px) { .dashboard { grid-template-columns: 3fr 2fr; } }

        .card {
            background: rgba(10, 10, 10, 0.8); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--border); border-radius: 16px; padding: 2rem;
            box-shadow: 0 20px 40px rgba(0,0,0,0.6); transition: transform 0.3s ease, border-color 0.3s ease;
        }
        .card:hover { border-color: #222222; box-shadow: 0 20px 40px rgba(0,0,0,0.8), 0 0 30px rgba(74, 222, 128, 0.03); }

        .card h2 { font-size: 1.2rem; margin-bottom: 1.5rem; font-weight: 600; display: flex; align-items: center; gap: 0.5rem; }
        .card h2::before {
            content: ''; display: inline-block; width: 8px; height: 8px;
            background: var(--accent); border-radius: 50%; box-shadow: 0 0 10px var(--accent);
        }

        .input-group { margin-bottom: 1.5rem; }
        textarea {
            width: 100%; background: rgba(0, 0, 0, 0.5); border: 1px solid #333;
            border-radius: 10px; padding: 1rem; color: var(--text-main);
            font-family: 'Inter', sans-serif; font-size: 1rem; resize: vertical;
            min-height: 120px; transition: border-color 0.3s ease;
        }
        textarea:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 2px rgba(74, 222, 128, 0.1); }

        button {
            width: 100%; padding: 1rem; background: var(--text-main); color: var(--bg-color);
            border: none; border-radius: 8px; font-size: 1rem; font-weight: 600; cursor: pointer;
            transition: all 0.3s ease; position: relative; overflow: hidden;
        }
        button:hover { background: #ffffff; transform: translateY(-2px); box-shadow: 0 10px 20px rgba(255,255,255,0.1); }
        button:active { transform: translateY(1px); }
        button:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        
        .btn-copy {
            background: transparent; border: 1px solid #222; color: var(--text-main);
            margin-top: 1rem; padding: 0.8rem; font-family: 'Inter', sans-serif;
            transition: all 0.3s ease;
        }
        .btn-copy:hover {
            background: rgba(74, 222, 128, 0.05);
            border-color: var(--accent);
            color: var(--accent);
            box-shadow: 0 0 15px rgba(74, 222, 128, 0.2);
            transform: translateY(-1px);
        }

        .output-box {
            background: rgba(0, 0, 0, 0.8); border: 1px solid #222; border-radius: 8px;
            padding: 1.5rem; min-height: 150px; font-family: 'JetBrains Mono', monospace;
            font-size: 0.9rem; color: #a0a0a0; overflow-x: auto; white-space: pre-wrap;
        }

        .stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
        .stat-box { 
            background: linear-gradient(145deg, #0a0a0a 0%, #050505 100%); 
            border: 1px solid #1a1a1a; 
            padding: 1.5rem 1rem; 
            border-radius: 8px; 
            text-align: center; 
            box-shadow: inset 0 2px 10px rgba(0,0,0,0.5);
            position: relative;
            overflow: hidden;
        }
        .stat-box::after {
            content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 2px;
            background: linear-gradient(90deg, transparent, rgba(74, 222, 128, 0.2), transparent);
        }
        .stat-value { font-size: 2.2rem; font-weight: 700; color: #ffffff; margin-bottom: 0.3rem; font-family: 'JetBrains Mono', monospace; text-shadow: 0 0 10px rgba(255,255,255,0.1); }
        .stat-label { font-size: 0.8rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1px; }
        .accent-text { color: var(--accent) !important; text-shadow: 0 0 15px rgba(74, 222, 128, 0.4) !important; }

        .protocol-tag { display: inline-block; background: #222; color: #ccc; padding: 0.2rem 0.5rem; border-radius: 4px; font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; margin: 0.2rem; border: 1px solid #333; }

        @keyframes fadeInDown { from { opacity: 0; transform: translateY(-30px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
        
        .spinner { display: none; width: 20px; height: 20px; border: 2px solid rgba(0,0,0,0.1); border-top-color: #000; border-radius: 50%; animation: spin 0.8s linear infinite; position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); }
        .loading .btn-text { visibility: hidden; }
        .loading .spinner { display: block; }
        @keyframes spin { to { transform: translate(-50%, -50%) rotate(360deg); } }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="badge">Utility Online</div>
            <h1>SemanticStream</h1>
            <p class="subtitle">B2B Prompt Compression Utility. Paste your verbose prompt below to compile it into a hyper-dense protocol string ready for LLM consumption.</p>
        </header>

        <div class="dashboard">
            <div class="card">
                <h2>Compression Workspace</h2>
                <div class="input-group">
                    <textarea id="prompt-input" placeholder="Type a verbose request..."></textarea>
                </div>
                <button id="run-btn" onclick="compressPrompt()">
                    <span class="btn-text">Compress Prompt</span>
                    <div class="spinner"></div>
                </button>
                <h3 style="margin-top: 2rem; margin-bottom: 1rem; font-size: 1rem; color: #888;">Compressed Prompt (Ready for Claude/GPT)</h3>
                <div id="output-box" class="output-box">Waiting for input...</div>
                <button class="btn-copy" onclick="copyToClipboard()">📋 Copy to Clipboard</button>
            </div>

            <div class="card">
                <h2>Token Analytics</h2>
                <p style="color: var(--text-muted); font-size: 0.9rem; margin-bottom: 2rem;">
                    Semantic Compression Engine strips linguistic filler and translates intent into hyper-dense symbolic tags.
                </p>
                
                <div class="stat-grid" style="margin-bottom: 2rem;">
                    <div class="stat-box">
                        <div id="stat-orig" class="stat-value">-</div>
                        <div class="stat-label">Raw Length</div>
                    </div>
                    <div class="stat-box">
                        <div id="stat-comp" class="stat-value">-</div>
                        <div class="stat-label">Dense Length</div>
                    </div>
                    <div class="stat-box" style="grid-column: span 2;">
                        <div id="stat-saved" class="stat-value accent-text">0%</div>
                        <div class="stat-label">Bandwidth Saved</div>
                    </div>
                </div>
                
                <h3 style="font-size: 0.9rem; color: #888; margin-bottom: 0.5rem;">Recognized Protocol Tags</h3>
                <div>
                    <span class="protocol-tag">[cpp:debug]</span>
                    <span class="protocol-tag">[sec:audit]</span>
                    <span class="protocol-tag">[out:json]</span>
                    <span class="protocol-tag">[py:opt]</span>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function compressPrompt() {
            const inputEl = document.getElementById('prompt-input');
            const outputEl = document.getElementById('output-box');
            const btnEl = document.getElementById('run-btn');
            const rawText = inputEl.value.trim();
            
            if (!rawText) return;
            
            btnEl.classList.add('loading');
            btnEl.disabled = true;
            outputEl.innerHTML = '<span style="color: #666;">Compressing payload...</span>';
            
            const origLen = rawText.length;
            document.getElementById('stat-orig').innerText = origLen;
            
            try {
                const response = await fetch('/api/compress', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: rawText
                    })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    const reply = data.compressed_prompt || "";
                    outputEl.innerText = reply;
                    
                    const compLen = reply.length || 1;
                    const saved = Math.max(0, origLen - compLen);
                    const pct = origLen > 0 ? ((saved / origLen) * 100).toFixed(1) : 0;
                    
                    document.getElementById('stat-comp').innerText = compLen;
                    document.getElementById('stat-saved').innerText = pct + '%';
                } else {
                    outputEl.innerHTML = `<span style="color: #ff5555;">Error: ${data.error || 'Utility failure'}</span>`;
                }
            } catch (err) {
                outputEl.innerHTML = `<span style="color: #ff5555;">Network Error: ${err.message}</span>`;
            } finally {
                btnEl.classList.remove('loading');
                btnEl.disabled = false;
            }
        }
        
        function copyToClipboard() {
            const outputEl = document.getElementById('output-box');
            const textToCopy = outputEl.innerText;
            if (!textToCopy || textToCopy === 'Waiting for input...' || textToCopy === 'Compressing payload...') {
                return;
            }
            
            navigator.clipboard.writeText(textToCopy).then(() => {
                const copyBtn = document.querySelector('.btn-copy');
                const originalText = copyBtn.innerText;
                copyBtn.innerText = '✅ Copied!';
                setTimeout(() => { copyBtn.innerText = originalText; }, 2000);
            }).catch(err => {
                alert('Failed to copy: ' + err);
            });
        }
    </script>
</body>
</html>
"""

@app.get("/")
@app.get("/{full_path:path}")
async def root():
    return HTMLResponse(content=html_content, status_code=200)

@app.post("/api/compress")
async def compress_endpoint(request: Request):
    """
    Stateless Local Compiler.
    Receives raw text, runs protocol_mapper, returns dense string.
    No LLM inference.
    """
    try:
        payload: dict = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON body"},
        )

    raw_text = payload.get("text", "")

    # ── Compile (Stateless) ───────────────────────────────────
    compiled_text, tags_found = compile(raw_text)

    # ── Log Transformation Efficiency ─────────────────────────
    if raw_text:
        orig_words = len(raw_text.split())
        comp_len = len(compiled_text)
        print("=" * 50)
        print("[COMPRESSION UTILITY] Transformation Efficiency")
        print(f"Original Token Count (words): {orig_words}")
        print(f"Compiled Token Count (chars): {comp_len}")
        if tags_found:
            print(f"Protocol Tags Extracted: {' '.join(tags_found)}")
        print("Compiled Payload Transmitted to UI:")
        print(f"--> {compiled_text}")
        print("=" * 50)
        log_savings(raw_text, compiled_text)

    return JSONResponse(status_code=200, content={"compressed_prompt": compiled_text})
