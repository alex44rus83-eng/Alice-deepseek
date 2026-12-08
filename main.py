
import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.post("/")
async def alice_webhook(request: Request):
    try:
        body = await request.json()
        user_text = body.get("request", {}).get("original_utterance", "")
        
        if not user_text:
            return JSONResponse(content={
                "response": {"text": "Привет! Я работаю. Спроси меня о чем-нибудь.", "end_session": False},
                "version": "1.0"
            })

        # Временный ответ без DeepSeek
        answer = f"Я тебя услышал! Ты сказал: {user_text}"

        return JSONResponse(content={
            "response": {"text": answer, "end_session": False},
            "version": "1.0"
        })

    except Exception as e:
        print(f"Error: {e}")
        return JSONResponse(content={
            "response": {"text": "Произошла ошибка.", "end_session": False},
            "version": "1.0"
        })
