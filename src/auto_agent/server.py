from __future__ import annotations

import argparse
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .config import load_settings
from .coordinator import Coordinator
from .storage import TaskStore


APP_DIR = Path(__file__).resolve().parents[2]
STORE = TaskStore(APP_DIR / "data" / "tasks.jsonl")
COORDINATOR = Coordinator(load_settings(), STORE)


HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Auto Agent Starter</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f8fa;
      --panel: #ffffff;
      --ink: #1f2937;
      --muted: #5f6b7a;
      --line: #d8dee8;
      --accent: #0f766e;
      --accent-dark: #0b5f59;
      --warn: #b45309;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", "Microsoft YaHei", Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
    }
    .shell {
      min-height: 100vh;
      display: grid;
      grid-template-columns: 280px 1fr;
    }
    aside {
      border-right: 1px solid var(--line);
      background: #eef2f6;
      padding: 24px 20px;
    }
    h1 {
      font-size: 22px;
      line-height: 1.2;
      margin: 0 0 20px;
      letter-spacing: 0;
    }
    .agent-list {
      display: grid;
      gap: 8px;
      margin-top: 16px;
    }
    .agent {
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 14px;
    }
    .agent strong {
      display: block;
      font-size: 13px;
      margin-bottom: 3px;
    }
    .agent span {
      color: var(--muted);
      font-size: 12px;
    }
    main {
      display: grid;
      grid-template-rows: auto 1fr auto;
      height: 100vh;
    }
    header {
      background: var(--panel);
      border-bottom: 1px solid var(--line);
      padding: 18px 24px;
    }
    header h2 {
      margin: 0;
      font-size: 18px;
    }
    header p {
      margin: 6px 0 0;
      color: var(--muted);
      font-size: 13px;
    }
    #messages {
      overflow: auto;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .message {
      max-width: 920px;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px 16px;
      background: var(--panel);
      white-space: pre-wrap;
      line-height: 1.55;
      font-size: 14px;
    }
    .message.user {
      align-self: flex-end;
      background: #e8f3f1;
      border-color: #b7d8d3;
    }
    .message.agent {
      align-self: flex-start;
    }
    .task-id {
      display: block;
      color: var(--muted);
      margin-top: 10px;
      font-size: 12px;
    }
    form {
      border-top: 1px solid var(--line);
      background: var(--panel);
      padding: 16px 24px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 12px;
    }
    textarea {
      resize: none;
      min-height: 54px;
      max-height: 160px;
      padding: 12px;
      border: 1px solid var(--line);
      border-radius: 8px;
      font: inherit;
      line-height: 1.4;
    }
    button {
      border: 0;
      border-radius: 8px;
      padding: 0 20px;
      background: var(--accent);
      color: white;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
      min-width: 96px;
    }
    button:hover { background: var(--accent-dark); }
    button:disabled { opacity: .55; cursor: wait; }
    @media (max-width: 820px) {
      .shell { grid-template-columns: 1fr; }
      aside { display: none; }
      main { height: 100vh; }
      form { grid-template-columns: 1fr; }
      button { min-height: 44px; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside>
      <h1>Auto Agent Starter</h1>
      <div class="agent-list">
        <div class="agent"><strong>总控 agent</strong><span>理解需求、拆任务、路由、验收</span></div>
        <div class="agent"><strong>代码 agent</strong><span>代码、脚本、接口、部署</span></div>
        <div class="agent"><strong>文档 agent</strong><span>PPT、Word、PDF、报告</span></div>
        <div class="agent"><strong>数据 agent</strong><span>Excel、CSV、指标、图表</span></div>
        <div class="agent"><strong>调研 agent</strong><span>资料、竞品、市场、名单</span></div>
        <div class="agent"><strong>业务 agent</strong><span>钉钉、邮件、CRM、审批</span></div>
      </div>
    </aside>
    <main>
      <header>
        <h2>和总控 agent 对话</h2>
        <p>它会自动判断该调用哪个专业 agent，并记录每次任务。</p>
      </header>
      <section id="messages">
        <div class="message agent">输入一个任务，例如：“帮我调研韩国 AI 集成商并生成表格” 或 “帮我搭建一个内部报表系统”。</div>
      </section>
      <form id="chat-form">
        <textarea id="message" placeholder="把任务发给总控 agent..." required></textarea>
        <button id="send" type="submit">发送</button>
      </form>
    </main>
  </div>
  <script>
    const form = document.getElementById("chat-form");
    const input = document.getElementById("message");
    const send = document.getElementById("send");
    const messages = document.getElementById("messages");

    function addMessage(text, kind, taskId) {
      const node = document.createElement("div");
      node.className = `message ${kind}`;
      node.textContent = text;
      if (taskId) {
        const id = document.createElement("span");
        id.className = "task-id";
        id.textContent = `任务记录：${taskId}`;
        node.appendChild(id);
      }
      messages.appendChild(node);
      messages.scrollTop = messages.scrollHeight;
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      addMessage(text, "user");
      input.value = "";
      send.disabled = true;
      try {
        const response = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text })
        });
        const data = await response.json();
        addMessage(data.answer || data.error, "agent", data.task_id);
      } catch (error) {
        addMessage(`请求失败：${error}`, "agent");
      } finally {
        send.disabled = false;
        input.focus();
      }
    });
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path != "/":
            self._send_json({"error": "not found"}, status=404)
            return
        payload = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self) -> None:
        if self.path != "/chat":
            self._send_json({"error": "not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            message = str(body.get("message", "")).strip()
        except Exception:
            self._send_json({"error": "请求格式不是有效 JSON。"}, status=400)
            return
        if not message:
            self._send_json({"error": "消息不能为空。"}, status=400)
            return
        response = COORDINATOR.handle(message)
        self._send_json(
            {
                "task_id": response.task_id,
                "routed_to": response.routed_to,
                "route_reason": response.route_reason,
                "answer": response.answer,
            }
        )

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Auto Agent Starter chat server.")
    parser.add_argument("--host", default=load_settings().host)
    parser.add_argument("--port", type=int, default=load_settings().port)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Auto Agent Starter is running at http://{args.host}:{args.port}")
    server.serve_forever()
