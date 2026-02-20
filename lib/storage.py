"""간단한 JSON 기반 저장소. 세션별 기록 저장 후 누적 순위 계산에 사용."""
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import json

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RECORDS_FILE = DATA_DIR / "records.json"
DEFAULT_RANKING_FILE = DATA_DIR / "default_ranking.json"


def _ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_default_ranking() -> List[Dict[str, Any]]:
    """순위 탭에 항상 먼저 보여줄 기본 명단(샘플 이미지 기준). 확정·저장과 무관."""
    _ensure_data_dir()
    if not DEFAULT_RANKING_FILE.exists():
        return []
    with open(DEFAULT_RANKING_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_sessions() -> List[Dict[str, Any]]:
    """저장된 모든 세션 로드. [{ date, workout_type, entries: [...] }, ...]"""
    _ensure_data_dir()
    if not RECORDS_FILE.exists():
        return []
    with open(RECORDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_session(workout_type: str, entries: List[Dict[str, Any]]) -> None:
    """오늘 날짜로 세션 하나 추가 저장."""
    _ensure_data_dir()
    sessions = load_sessions()
    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    sessions.append({
        "date": today,
        "workout_type": workout_type,
        "entries": [{"name": e["name"], "record": e["record"], "difficulty": e["difficulty"]} for e in entries],
    })
    with open(RECORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(sessions, f, ensure_ascii=False, indent=2)
