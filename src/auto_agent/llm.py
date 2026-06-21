from __future__ import annotations

import json
import urllib.error
import urllib.request


def call_openai_responses(api_key: str, model: str, system: str, user: str) -> str:
    payload = {
        "model": model,
        "input": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        return f"OpenAI API 调用失败：HTTP {exc.code}\n{detail}"
    except Exception as exc:
        return f"OpenAI API 调用失败：{exc}"

    text_chunks = []
    for item in body.get("output", []):
        for content in item.get("content", []):
            if content.get("type") == "output_text":
                text_chunks.append(content.get("text", ""))
    return "\n".join(chunk for chunk in text_chunks if chunk).strip() or json.dumps(body, ensure_ascii=False, indent=2)
