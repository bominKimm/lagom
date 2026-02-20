"""LLM API 호출 (이미지 + 프롬프트 -> 기록 테이블 JSON)."""
import base64
import json
import os
import re
from typing import List, Dict, Any

from .prompts import load_prompt


def _get_client():
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("openai 패키지가 필요합니다. pip install openai")
    key = (os.environ.get("OPENAI_API_KEY") or "").strip().strip('"').strip("'")
    if not key:
        raise ValueError("OpenAI 사용 시 .env에 OPENAI_API_KEY를 설정해 주세요.")
    return OpenAI(api_key=key)


def extract_record_table_from_image(
    image_bytes: bytes,
    member_names: List[str] | None = None,
) -> List[Dict[str, Any]]:
    """
    칠판 기록 이미지 bytes를 받아 LLM으로 추출한 뒤
    [{"name": "...", "record": "...", "difficulty": "AD"|"FN"|"WN"}, ...] 형태로 반환.
    member_names가 있으면 손글씨가 불명확할 때 이 목록 중 가장 비슷한 이름으로 추출하도록 힌트로 전달합니다.
    """
    prompt_data = load_prompt("extract_record_table")
    system = prompt_data.get("system", "")
    user_template = prompt_data.get("user", "")

    if member_names:
        name_hint = (
            "등록된 회원 이름 목록입니다. 손글씨가 흐리거나 애매할 때는 이 목록에 있는 이름 중 이미지와 가장 잘 맞는 것으로 추출하세요. (없으면 이미지에 보이는 대로 적으세요)\n회원 목록: "
            + ", ".join(member_names)
        )
        user_template = user_template.rstrip() + "\n\n**" + name_hint + "**"

    client = _get_client()
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    ext = "jpeg" if image_bytes[:3] == b"\xff\xd8\xff" else "png"
    media_type = f"image/{ext}"

    model = os.environ.get("LAGOM_LLM_MODEL", "gpt-4o")
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_template},
                    {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{b64}"}},
                ],
            },
        ],
        max_completion_tokens=4096,
    )
    msg = response.choices[0].message
    raw = msg.content
    if isinstance(raw, list):
        raw = "".join(
            part.get("text", "") if isinstance(part, dict) else "" for part in raw
        )
    if raw is None or not (raw and raw.strip()):
        raise ValueError(
            "모델이 빈 응답을 반환했습니다. "
            "이미지를 다시 올리거나, .env에서 LAGOM_LLM_MODEL을 gpt-4o 등 다른 모델로 바꿔 보세요."
        )
    text = raw.strip()
    if "```" in text:
        text = re.sub(r"```(?:json)?\s*", "", text)
        text = re.sub(r"```\s*$", "", text).strip()
    json_match = re.search(r"\[[\s\S]*\]", text)
    if json_match:
        text = json_match.group(0)
    if not text or not text.startswith("["):
        raise ValueError(
            "모델이 JSON 배열을 반환하지 않았습니다. "
            "응답 일부: " + (raw[:200] + "..." if len(raw) > 200 else raw)
        )
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON 파싱 실패: {e}. 응답 일부: {text[:300]}...")
    result = []
    for row in data:
        name = (row.get("name") or row.get("이름") or "").strip()
        record = str(row.get("record") or row.get("기록") or "")
        diff = (row.get("difficulty") or row.get("난이도") or "").strip().upper()
        if diff not in ("AD", "FN", "WN"):
            diff = "FN"
        result.append({"name": name, "record": record, "difficulty": diff})
    return result
