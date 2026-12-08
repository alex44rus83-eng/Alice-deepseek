import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"

@app.post("/")
async def alice_webhook(request: Request):
    try:
        body = await request.json()
        user_text = body.get("request", {}).get("original_utterance", "")
        
        # Если это первый запуск навыка (Алиса прислала пустой текст)
        if not user_text:
            return JSONResponse(content={
                "response": {"text": "Привет! Я подключен к DeepSeek. Спроси меня о чем-нибудь.", "end_session": False},
                "version": "1.0"
            })

        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "Ты — полезный ассистент. Отвечай кратко и по делу."},
                {"role": "user", "content": user_text}
            ],
            "stream": False
        }

        # Увеличиваем таймаут до 6 секунд, чтобы DeepSeek успел ответить
        async with httpx.AsyncClient(timeout=6.0) as client:
            response = await client.post(DEEPSEEK_API_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            answer = data["choices"][0]["message"]["content"]

        return JSONResponse(content={
            "response": {"text": answer, "end_session": False},
            "version": "1.0"
        })

    except httpx.TimeoutException:
        return JSONResponse(content={
            "response": {"text": "Извини, я задумался и не успел ответить. Попробуй еще раз.", "end_session": False},
            "version": "1.0"
        })
    except Exception as e:
        # Выводим ошибку в логи Render, чтобы мы могли ее увидеть
        print(f"ОШИБКА: {e}")
        return JSONResponse(content={
            "response": {"text": "Произошла ошибка. Попробуй позже.", "end_session": False},
            "version": "1.0"
        })
