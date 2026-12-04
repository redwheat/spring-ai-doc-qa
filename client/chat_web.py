# -*- coding: utf-8 -*-
"""带界面的业务文档问答客户端（零依赖，只用 Python 标准库）。

浏览器打开 http://localhost:8000，输入中文问题，点发送。
这层 Python 干两件事：提供网页 + 把问题转发给 Spring AI 的 /chat 接口
（让浏览器同源访问 Python，避开跨域问题）。
"""

import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

JAVA_URL = "http://localhost:8080/chat"
PORT = 8000

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>业务文档问答</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: -apple-system, "Microsoft YaHei", sans-serif; max-width: 760px;
         margin: 48px auto; padding: 0 20px; color: #1f2937; }
  h1 { font-size: 22px; margin-bottom: 4px; }
  .sub { color: #6b7280; font-size: 14px; margin-bottom: 24px; }
  .box { border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px;
         box-shadow: 0 2px 8px rgba(0,0,0,.04); }
  textarea { width: 100%; height: 80px; border: 1px solid #d1d5db; border-radius: 8px;
             padding: 12px; font-size: 15px; resize: vertical; font-family: inherit; }
  .row { display: flex; justify-content: space-between; align-items: center; margin-top: 12px; }
  .hint { color: #9ca3af; font-size: 13px; }
  button { background: #2563eb; color: #fff; border: none; border-radius: 8px;
           padding: 10px 22px; font-size: 15px; cursor: pointer; }
  button:disabled { background: #93c5fd; cursor: not-allowed; }
  .answer { margin-top: 20px; padding: 16px; background: #f9fafb; border-radius: 8px;
            min-height: 60px; white-space: pre-wrap; line-height: 1.7; font-size: 15px; }
  .answer.empty { color: #9ca3af; }
</style>
</head>
<body>
  <h1>业务文档问答</h1>
  <div class="sub">基于本地报销规范文档，问一句，它照着文档答</div>
  <div class="box">
    <textarea id="q" placeholder="输入中文问题，比如：深圳出差住宿一晚 700，能报多少？"></textarea>
    <div class="row">
      <span class="hint">Ctrl + 回车 也能发送</span>
      <button id="btn" onclick="send()">发送</button>
    </div>
    <div class="answer empty" id="a">回答会显示在这里</div>
  </div>
<script>
function send() {
  const q = document.getElementById('q').value.trim();
  if (!q) return;
  const btn = document.getElementById('btn');
  const a = document.getElementById('a');
  btn.disabled = true;
  a.className = 'answer';
  a.textContent = '思考中…';
  fetch('/ask', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text: q})
  }).then(r => r.json()).then(data => {
    a.textContent = data.answer;
    btn.disabled = false;
  }).catch(e => {
    a.textContent = '调用失败：' + e;
    btn.disabled = false;
  });
}
document.getElementById('q').addEventListener('keydown', e => {
  if (e.ctrlKey && e.key === 'Enter') send();
});
</script>
</body>
</html>"""


def ask_java(question: str) -> str:
    """把中文问题转发给 Spring AI 的 /chat 接口。"""
    data = json.dumps({"text": question}).encode("utf-8")
    req = urllib.request.Request(
        JAVA_URL,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        html = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        question = json.loads(body.decode("utf-8")).get("text", "")
        try:
            answer = ask_java(question)
        except Exception as e:
            answer = "调用失败：" + str(e)
        data = json.dumps({"answer": answer}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        pass  # 静默，别把控制台刷满访问日志


if __name__ == "__main__":
    print("问答页面已启动，浏览器打开 http://localhost:%d" % PORT)
    ThreadingHTTPServer(("localhost", PORT), Handler).serve_forever()
