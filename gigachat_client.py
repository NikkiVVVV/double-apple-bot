"""Лёгкий async-клиент GigaChat (Sber). OAuth + chat completions."""

import asyncio
import logging
import ssl
import time
import uuid
from typing import Optional

import aiohttp

log = logging.getLogger("gigachat")

OAUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
CHAT_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
DEFAULT_MODEL = "GigaChat"
DEFAULT_SCOPE = "GIGACHAT_API_PERS"


class GigaChat:
    def __init__(
        self,
        auth_key: str,
        model: str = DEFAULT_MODEL,
        scope: str = DEFAULT_SCOPE,
    ) -> None:
        self._auth_key = auth_key
        self._model = model
        self._scope = scope
        self._token: Optional[str] = None
        self._token_exp: float = 0.0
        self._lock = asyncio.Lock()

        # GigaChat ходит через self-signed Минцифры — для простоты на Railway отключаем проверку
        self._ssl_ctx = ssl.create_default_context()
        self._ssl_ctx.check_hostname = False
        self._ssl_ctx.verify_mode = ssl.CERT_NONE

    async def _ensure_token(self) -> str:
        async with self._lock:
            if self._token and time.time() < self._token_exp - 60:
                return self._token

            headers = {
                "Authorization": f"Basic {self._auth_key}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            }
            data = {"scope": self._scope}

            async with aiohttp.ClientSession() as s:
                async with s.post(OAUTH_URL, headers=headers, data=data, ssl=self._ssl_ctx) as r:
                    r.raise_for_status()
                    payload = await r.json()

            self._token = payload["access_token"]
            # expires_at в миллисекундах от Sber
            exp_ms = payload.get("expires_at")
            self._token_exp = (exp_ms / 1000) if exp_ms else (time.time() + 25 * 60)
            log.info("got new GigaChat token")
            return self._token

    async def chat(
        self,
        system: str,
        user: str,
        *,
        max_tokens: int = 300,
        temperature: float = 1.1,
        prior_assistant: Optional[str] = None,
    ) -> str:
        token = await self._ensure_token()
        messages = [{"role": "system", "content": system}]
        if prior_assistant:
            # реплика, на которую сейчас отвечает пользователь — даём контекст модели
            messages.append({"role": "assistant", "content": prior_assistant})
        messages.append({"role": "user", "content": user})
        body = {
            "model": self._model,
            "temperature": temperature,
            "top_p": 0.9,
            "max_tokens": max_tokens,
            "messages": messages,
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        async with aiohttp.ClientSession() as s:
            async with s.post(CHAT_URL, headers=headers, json=body, ssl=self._ssl_ctx) as r:
                r.raise_for_status()
                payload = await r.json()
        return payload["choices"][0]["message"]["content"].strip()
