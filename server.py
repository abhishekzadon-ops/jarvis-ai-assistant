import datetime
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import brain
import memory_db
import router

load_dotenv()
memory_db.init_db()

PIN = os.getenv("JARVIS_PIN", "1234")
app = FastAPI(title="Jarvis Hub")
history = []

class AskRequest(BaseModel):
    pin: str
    message: str

def build_system_prompt() -> dict:
    now = datetime.datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    facts = memory_db.get_all_facts()
    facts_text = ", ".join(f"{k}: {v}" for k, v in facts.items()) or "none yet"
    return {
        "role": "system",
        "content": (
            "You are Jarvis, a concise personal AI assistant. "
            f"Current local date and time: {now}. "
            f"Known facts about the user: {facts_text}. "
            "Keep replies to 1-2 short sentences."
        ),
    }

@app.post("/ask")
def ask_jarvis(req: AskRequest):
    if req.pin != PIN:
        raise HTTPException(status_code=401, detail="Wrong PIN")

    text = req.message.strip()
    memory_db.log_message("user", text)

    fast_reply = router.try_fast_command(text)
    if fast_reply is not None:
        reply, mode = fast_reply, "Fast Router"
    else:
        history.append({"role": "user", "content": text})
        reply, mode = brain.think([build_system_prompt()] + history[-6:])
        history.append({"role": "assistant", "content": reply})

    memory_db.log_message("assistant", reply)
    return {"reply": reply, "mode": mode}

@app.get("/", response_class=HTMLResponse)
def mobile_ui():
    return """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Jarvis Mobile</title>
<style>
  body{font-family:system-ui,sans-serif;max-width:520px;margin:0 auto;padding:16px;background:#0f172a;color:#f8fafc}
  h2{margin:0 0 12px}
  #log{height:60vh;overflow-y:auto;border:1px solid #334155;padding:12px;border-radius:10px;margin-bottom:12px}
  .msg{margin:8px 0}.u{color:#38bdf8}.j{color:#e2e8f0}.m{font-size:12px;color:#94a3b8}
  input,button{padding:12px;border-radius:8px;border:none;font-size:16px}
  #pin{width:90px;margin-bottom:8px}#q{width:72%}button{width:24%;background:#0284c7;color:#fff;font-weight:600}
</style></head><body>
<h2>Jarvis Mobile Hub</h2>
<input id="pin" type="password" placeholder="PIN" value="1234">
<div id="log"></div>
<input id="q" placeholder="Type or use phone mic...">
<button onclick="send()">Send</button>
<script>
async function send(){
  const q=document.getElementById('q'), log=document.getElementById('log');
  const text=q.value.trim(); if(!text) return; q.value='';
  log.innerHTML+=`<div class="msg u"><b>You:</b> ${text}</div>`;
  const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({pin:document.getElementById('pin').value,message:text})});
  const d=await r.json();
  log.innerHTML+=`<div class="msg j"><b>Jarvis:</b> ${d.reply||d.detail} <span class="m">[${d.mode||'Error'}]</span></div>`;
  log.scrollTop=log.scrollHeight;
}
</script></body></html>"""