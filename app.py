#!/usr/bin/env python3
# macmini_ollama_sample_app/app.py
# 依存ライブラリなしで動く、Ollama呼び出し用の最小Webアプリです。
# Mac mini上で起動し、MacBookなど同一LAN内の端末からブラウザでアクセスします。

from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json
import os
import urllib.request
import urllib.error
import time
from html import escape

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))

# Mac mini内のOllamaだけを呼び出します。通常は 127.0.0.1 のままでOKです。
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")

# gemma4 で入っている想定。違う場合は起動時に OLLAMA_MODEL=モデル名 を指定してください。
DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "gemma4")

SYSTEM_PREFIX = """あなたは市役所職員向けの業務補助AIです。
- 断定しすぎず、確認補助として回答してください。
- 根拠が不明な場合は「確認が必要」と明記してください。
- 個人情報や機密情報の入力には注意を促してください。
- 日本語で簡潔に回答してください。
"""


HTML = """<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <title>Mac mini ローカルLLMサンプル</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {
      font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif;
      color: #172033;
      background: #f5f7fb;
    }
    body {
      margin: 0;
      padding: 32px;
    }
    .wrap {
      max-width: 920px;
      margin: 0 auto;
    }
    .card {
      background: white;
      border: 1px solid #e6e8ef;
      border-radius: 18px;
      padding: 24px;
      box-shadow: 0 8px 30px rgba(0,0,0,0.06);
      margin-bottom: 18px;
    }
    h1 {
      margin: 0 0 8px;
      font-size: 26px;
    }
    p {
      line-height: 1.75;
    }
    label {
      display: block;
      font-weight: 700;
      margin: 18px 0 8px;
    }
    input, textarea {
      width: 100%;
      box-sizing: border-box;
      border: 1px solid #cfd6e4;
      border-radius: 12px;
      padding: 12px 14px;
      font-size: 16px;
      background: #fff;
    }
    textarea {
      min-height: 170px;
      resize: vertical;
    }
    button {
      margin-top: 14px;
      border: none;
      border-radius: 999px;
      padding: 12px 22px;
      font-size: 16px;
      font-weight: 700;
      cursor: pointer;
      background: #172033;
      color: white;
    }
    button:disabled {
      opacity: 0.6;
      cursor: wait;
    }
    .answer {
      white-space: pre-wrap;
      background: #101827;
      color: #f8fafc;
      padding: 18px;
      border-radius: 14px;
      line-height: 1.75;
      min-height: 120px;
    }
    .muted {
      color: #667085;
      font-size: 14px;
    }
    .ok {
      color: #147a3e;
      font-weight: 700;
    }
    .ng {
      color: #b42318;
      font-weight: 700;
    }
    code {
      background: #eef2f7;
      padding: 2px 6px;
      border-radius: 6px;
    }
  </style>
</head>
<body>
  <main class="wrap">
    <section class="card">
      <h1>Mac mini ローカルLLMサンプル</h1>
      <p>
        この画面は、Mac mini上で動いているWebアプリから、同じMac mini内の
        <code>Ollama</code> を呼び出すテスト用アプリです。
      </p>
      <p class="muted">
        WebアプリはLANに公開しますが、Ollama APIは <code>127.0.0.1:11434</code> のまま内部利用します。
      </p>
      <p id="status" class="muted">状態確認中...</p>
    </section>

    <section class="card">
      <label for="model">Ollamaモデル名</label>
      <input id="model" value="__DEFAULT_MODEL__" placeholder="例: gemma4, gemma3:4b など">

      <label for="prompt">質問・依頼内容</label>
      <textarea id="prompt">市役所の職員向けに、ローカルLLMを使うときの注意点を3つにまとめてください。</textarea>

      <button id="send">送信</button>
    </section>

    <section class="card">
      <h2>回答</h2>
      <div id="answer" class="answer">ここに回答が表示されます。</div>
      <p id="meta" class="muted"></p>
    </section>
  </main>

  <script>
    const statusEl = document.getElementById("status");
    const answerEl = document.getElementById("answer");
    const metaEl = document.getElementById("meta");
    const sendBtn = document.getElementById("send");

    async function health() {
      try {
        const res = await fetch("/health");
        const data = await res.json();
        if (data.ollama_ok) {
          statusEl.innerHTML = '<span class="ok">Ollama接続OK</span> / 利用可能モデル: ' + (data.models || []).join(", ");
        } else {
          statusEl.innerHTML = '<span class="ng">Ollama接続NG</span> / ' + (data.error || "Ollamaに接続できません");
        }
      } catch (e) {
        statusEl.innerHTML = '<span class="ng">Webアプリ状態確認NG</span>';
      }
    }

    async function send() {
      const model = document.getElementById("model").value.trim();
      const prompt = document.getElementById("prompt").value.trim();

      if (!prompt) {
        alert("質問を入力してください");
        return;
      }

      sendBtn.disabled = true;
      answerEl.textContent = "生成中です。初回はモデル読み込みで少し時間がかかります...";
      metaEl.textContent = "";

      const started = Date.now();

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({model, prompt})
        });

        const data = await res.json();
        if (!res.ok) {
          answerEl.textContent = data.error || "エラーが発生しました";
          return;
        }

        answerEl.textContent = data.answer || "(空の回答)";
        metaEl.textContent = `model=${data.model} / ${((Date.now() - started) / 1000).toFixed(1)}秒`;
      } catch (e) {
        answerEl.textContent = "通信エラー: " + e.message;
      } finally {
        sendBtn.disabled = false;
      }
    }

    sendBtn.addEventListener("click", send);
    health();
  </script>
</body>
</html>
""".replace("__DEFAULT_MODEL__", DEFAULT_MODEL)


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("[%s] %s - %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), self.client_address[0], fmt % args))

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            self._send_html(HTML)
            return

        if self.path == "/health":
            try:
                req = urllib.request.Request(f"{OLLAMA_URL}/api/tags", method="GET")
                with urllib.request.urlopen(req, timeout=5) as res:
                    data = json.loads(res.read().decode("utf-8"))
                models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
                self._send_json(200, {
                    "web_app_ok": True,
                    "ollama_ok": True,
                    "ollama_url": OLLAMA_URL,
                    "models": models
                })
            except Exception as e:
                self._send_json(200, {
                    "web_app_ok": True,
                    "ollama_ok": False,
                    "ollama_url": OLLAMA_URL,
                    "error": str(e)
                })
            return

        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/chat":
            self._send_json(404, {"error": "not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            data = json.loads(raw or "{}")

            model = (data.get("model") or DEFAULT_MODEL).strip()
            prompt = (data.get("prompt") or "").strip()

            if not prompt:
                self._send_json(400, {"error": "prompt is required"})
                return

            full_prompt = SYSTEM_PREFIX + "\n\n---\nユーザー依頼:\n" + prompt

            payload = {
                "model": model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3
                }
            }

            req = urllib.request.Request(
                f"{OLLAMA_URL}/api/generate",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=180) as res:
                result = json.loads(res.read().decode("utf-8"))

            self._send_json(200, {
                "model": result.get("model", model),
                "answer": result.get("response", ""),
                "done": result.get("done", False)
            })

        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", errors="replace")
            self._send_json(500, {"error": f"Ollama HTTP error: {e.code} {msg}"})
        except Exception as e:
            self._send_json(500, {"error": str(e)})


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("====================================================")
    print("Mac mini Ollama Sample App")
    print(f"Web app:     http://0.0.0.0:{PORT}")
    print(f"Ollama URL:  {OLLAMA_URL}")
    print(f"Model:       {DEFAULT_MODEL}")
    print("MacBookからは http://Mac miniのIPアドレス:%s を開いてください。" % PORT)
    print("停止するには Ctrl + C")
    print("====================================================")
    server.serve_forever()


if __name__ == "__main__":
    main()
