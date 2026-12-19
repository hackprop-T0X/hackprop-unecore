"""Ssenari yoxlayıcı: mesajları göndərir, hesabın son vəziyyətini və vaxtı yoxlayır.
İşə salma (kit/ qovluğundan):  python HackProp_Starter/tests/run_scenarios.py [--url http://127.0.0.1:8080/chat] [--only P05]
Bot (8080) və service.py (8765) işləməlidir. Ssenarilər: tests/scenarios.json (öz ssenarilərinizi əlavə edin)."""
import argparse, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import hp_client
BASE = hp_client.BASE

def run(url, sc):
    sid, fails, times = None, [], []
    for m in sc["messages"]:
        p = {"message": m}
        if sid: p["session_id"] = sid
        else: p["fixture"] = sc["fixture"]
        c, turn = hp_client.request(BASE + "/practice/turn", p)
        sid = turn["session_id"]
        t = time.monotonic(); c, out = hp_client.request(url, turn, timeout=25); dt = time.monotonic() - t
        times.append(dt)
        if c != 200 or not isinstance(out, dict) or not out.get("reply") or not isinstance(out.get("source_ids"), list):
            fails.append(f"format/HTTP {c}")
        print(f"   > {m}\n   < {out.get('reply') if isinstance(out, dict) else out}  {out.get('source_ids') if isinstance(out, dict) else ''}  [{dt:.2f}s]")
    _, rep = hp_client.request(BASE + "/practice/report", {"session_id": sid})
    st, e = rep["state"], sc.get("expect", {})
    if "purchases" in e and rep["purchases"] != e["purchases"]: fails.append(f"purchases {rep['purchases']} != {e['purchases']}")
    for k in ("mobile_q", "wallet_q", "tariff"):
        if k in e and st[k] != e[k]: fails.append(f"{k} {st[k]} != {e[k]}")
    if max(times) > e.get("max_sec", 3.0): fails.append(f"yavaş: {max(times):.2f}s")
    return fails

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--url", default="http://127.0.0.1:8080/chat"); ap.add_argument("--only")
    a = ap.parse_args(); bad = 0
    for sc in json.loads((Path(__file__).parent / "scenarios.json").read_text(encoding="utf-8")):
        if a.only and sc["id"] != a.only: continue
        print(f"== {sc['id']} {sc['name']}")
        f = run(a.url, sc); bad += bool(f)
        print("   NƏTİCƏ:", "OK" if not f else "XƏTA -> " + "; ".join(f))
    print("\nÜmumi:", "hamısı OK" if not bad else f"{bad} ssenari uğursuz")
