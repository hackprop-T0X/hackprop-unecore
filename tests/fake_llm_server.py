"""YALNIZ TEST: açar sözlərlə saxta LLM ilə köməkçini 8080-də işə salır (alış axınını modelsiz yoxlamaq üçün).
Qovluq quruluşu: kit/HackProp_Starter/tests/ . Əvvəlcə kit/ qovluğunda `python service.py` işləməlidir."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; KIT = ROOT.parent
sys.path[:0] = [str(ROOT), str(KIT)]
from starter import server
from assistant import Assistant

def fake(system, msgs):
    msg = msgs[-1]["content"].split("MESSAGE:", 1)[1].strip().lower()
    if "pulqabımdan istifadə etmə" in msg: return json.dumps({"intent": "decline", "no_wallet": True})
    if msg.startswith("bəli"): return json.dumps({"intent": "confirm"})
    if "6 gb" in msg: return json.dumps({"intent": "buy", "pack_id": "NET-02"})
    if "3 gb" in msg: return json.dumps({"intent": "buy", "pack_id": "NET-01"})
    return json.dumps({"intent": "info", "reply": "test cavabı", "source_ids": ["NET-01"]})

with server(Assistant("http://127.0.0.1:8765", fake), 8080) as s:
    print("fake bot: http://127.0.0.1:8080/chat", flush=True); s.serve_forever()
