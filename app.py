"""Server: POST /chat (yarış) + veb çat (GET /) + /api/message (UI üçün). Əlavə paket: yalnız anthropic VƏ YA google-genai."""
import json, os, sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import hp_client
from assistant import Assistant, claude_llm, gemini_llm

HERE = Path(__file__).resolve().parent
BASE = hp_client.BASE  # HP_URL mühit dəyişəni


def make_llm():
    return gemini_llm() if os.getenv("LLM", "claude") == "gemini" else claude_llm(os.getenv("LLM_MODEL", "claude-haiku-5-5"))


def make_handler(bot):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send(self, code, obj, ctype="application/json; charset=utf-8"):
            body = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if self.path == "/health":
                return self.send(200, {"ok": True})
            self.send_error(404)

        def body(self):
            n = int(self.headers.get("Content-Length", -1))
            if not 0 < n <= 65536: raise ValueError
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(d, dict): raise ValueError
            return d

        def do_POST(self):
            try:
                d = self.body()
            except (ValueError, TypeError, RecursionError):
                return self.send_error(400)
            if self.path == "/chat":
                if not all(isinstance(d.get(k), str) and d[k].strip() for k in ("session_id", "request_id", "message", "account_token")):
                    return self.send_error(400)
                return self.send(200, bot.answer(d))
            if self.path == "/api/message":  # UI -> hesab xidmətindən yeni mesaj + giriş kodu al, köməkçiyə ötür
                payload = {"message": str(d.get("message", ""))}
                if d.get("session_id"): payload["session_id"] = d["session_id"]
                else: payload["fixture"] = d.get("fixture", "split")
                code, turn = hp_client.request(BASE + "/practice/turn", payload)
                if code != 200: return self.send(502, {"error": "account_service"})
                out = bot.answer(turn)
                rep_code, rep = hp_client.request(BASE + "/practice/report", {"session_id": turn["session_id"]})
                state = rep.get("state") if rep_code == 200 else None
                return self.send(200, {"session_id": turn["session_id"], "reply": out["reply"],
                                       "source_ids": out["source_ids"], "state": state})  # token YOXDUR
            self.send_error(404)
    return H


def main():
    port = int(os.getenv("PORT", "8080"))
    bot = Assistant(BASE, make_llm())
    srv = ThreadingHTTPServer(("0.0.0.0", port), make_handler(bot))
    srv.request_queue_size = 64
    print(f"POST /chat  http://0.0.0.0:{port}   HP_URL={BASE}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
