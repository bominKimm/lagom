"""회원 목록 기반 이름 자동 보정 (퍼지 매칭)."""
from pathlib import Path
from typing import List, Dict, Any, Tuple
import difflib

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MEMBERS_FILE = DATA_DIR / "members.txt"


def load_members() -> List[str]:
    """data/members.txt 에서 회원 이름 목록 로드 (한 줄에 한 이름)."""
    if not MEMBERS_FILE.exists():
        return []
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(MEMBERS_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
    return list(dict.fromkeys(lines))  # 순서 유지, 중복 제거


def _similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def correct_name(name: str, members: List[str], cutoff: float = 0.6) -> Tuple[str, bool]:
    """
    손글씨 이름(예: 보민)을 회원 목록에서 찾아 성까지 붙은 최종 이름(예: 김보민)으로 보정.
    1) 접미사 매칭: 회원명이 손글씨 이름으로 끝나면 해당 회원명 반환 (보민 -> 김보민)
    2) 완전 일치
    3) 퍼지 매칭
    반환: (보정된_이름, 매칭됨 여부)
    """
    if not name or not members:
        return (name or "", False)
    name = name.strip()
    if name in members:
        return (name, True)
    # 1) 접미사 매칭: members 중 이름이 'name'으로 끝나는 것 (성+이름 중 이름 부분)
    if len(name) >= 2:
        suffix_matches = [m for m in members if len(m) > len(name) and m.endswith(name)]
        if len(suffix_matches) == 1:
            return (suffix_matches[0], True)
        if len(suffix_matches) > 1:
            # 여러 명이면 유사도 가장 높은 것
            best = max(suffix_matches, key=lambda m: _similarity(name, m))
            return (best, True)
    # 2) 퍼지 매칭
    best = max(members, key=lambda m: _similarity(name, m))
    ratio = _similarity(name, best)
    if ratio >= cutoff:
        return (best, True)
    return (name, False)


def correct_entries(
    entries: List[Dict[str, Any]],
    members: List[str],
    cutoff: float = 0.6,
) -> List[Dict[str, Any]]:
    """
    entries 각 항목의 name을 회원 목록으로 보정.
    cutoff: 이 유사도 이상일 때만 자동 치환 (0~1, 기본 0.6).
    """
    if not members:
        return [e.copy() for e in entries]
    result = []
    for e in entries:
        row = e.copy()
        corrected, matched = correct_name(row.get("name", ""), members, cutoff=cutoff)
        row["name"] = corrected
        row["_name_matched"] = matched  # UI에서 미매칭 표시용
        result.append(row)
    return result
