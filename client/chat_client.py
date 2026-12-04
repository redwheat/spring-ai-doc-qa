# -*- coding: utf-8 -*-
"""业务文档问答客户端：调 Spring AI 的 POST /chat 接口。

零依赖，用 Python 标准库 urllib，python 直接跑：
    python client/chat_client.py
输入中文问题回车，输入 quit 退出。
"""

import json
import urllib.request

URL = "http://localhost:8080/chat"


def ask(question: str) -> str:
    """把一个中文问题发过去，拿回回答。"""
    data = json.dumps({"text": question}).encode("utf-8")
    req = urllib.request.Request(
        URL,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read().decode("utf-8")


def main():
    print("业务文档问答客户端，输入中文问题回车，输入 quit 退出。")
    while True:
        question = input("\nQ: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue
        try:
            print("A:", ask(question))
        except Exception as e:
            print("调用失败:", e)


if __name__ == "__main__":
    main()
