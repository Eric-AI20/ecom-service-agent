"""简易 Web 服务：提供前端聊天页面 + /chat API"""

import sys

# Windows 控制台默认 GBK 编码，LLM 返回的 emoji 无法输出，改为 UTF-8 兜底
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.staticfiles import StaticFiles

from app.agent.chat import EcomAgent
from app.config.settings import settings

agent = EcomAgent()


async def chat_api(request: Request) -> JSONResponse:
    body = await request.json()
    user_input = body.get("message", "").strip()
    if not user_input:
        return JSONResponse({"error": "消息不能为空"}, status_code=400)

    try:
        response = agent.chat(user_input)
        return JSONResponse({
            "reply": response.reply,
            "intent": response.intent.value,
            "confidence": response.confidence,
            "requires_human": response.requires_human,
        })
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


async def reset_api(request: Request) -> JSONResponse:
    agent.reset()
    return JSONResponse({"ok": True})


routes = [
    Route("/chat", chat_api, methods=["POST"]),
    Route("/reset", reset_api, methods=["POST"]),
]

app = Starlette(debug=False, routes=routes)
app.mount("/", StaticFiles(directory="app/static", html=True), name="static")


def main():
    import uvicorn
    print("=" * 50)
    print("  并夕夕 · 智能客服「小夕」— Web 演示")
    print("  打开 http://127.0.0.1:8080 开始对话")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8080)


if __name__ == "__main__":
    main()
