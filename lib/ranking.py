"""순위 계산: 난이도(AD > FN > WN) 우선, 그 다음 기록(For Time=짧을수록, AMRAP/EMOM=많을수록)."""
from typing import List, Dict, Any

# 난이도 순서 (숫자가 클수록 상위)
DIFFICULTY_ORDER = {"AD": 3, "FN": 2, "WN": 1}


def _parse_record(record_str: str, workout_type: str):
    """record 문자열을 정렬 가능한 값으로 변환. For Time이면 초 단위, AMRAP/EMOM이면 정수."""
    record_str = (record_str or "").strip()
    if workout_type == "For Time":
        # "MM:SS" -> 초
        if ":" in record_str:
            parts = record_str.split(":")
            if len(parts) == 2:
                try:
                    m, s = int(parts[0]), int(parts[1])
                    return m * 60 + s
                except ValueError:
                    pass
        return 999999  # 파싱 실패 시 맨 뒤
    else:
        # AMRAP, EMOM -> 라운드 수 (클수록 좋음)
        try:
            return int(record_str.replace(" ", ""))
        except ValueError:
            return -1


def sort_ranked(entries: List[Dict[str, Any]], workout_type: str) -> List[Dict[str, Any]]:
    """
    entries: [{"name", "record", "difficulty"}, ...]
    workout_type: "For Time" | "AMRAP" | "EMOM"
    난이도 AD > FN > WN 우선, 동일 난이도 내에서는
    - For Time: 기록(시간) 짧을수록 상위
    - AMRAP/EMOM: 기록(라운드) 많을수록 상위
    """
    key_for_time = workout_type == "For Time"

    def sort_key(item):
        diff = item.get("difficulty", "WN")
        order = DIFFICULTY_ORDER.get(diff, 0)
        val = _parse_record(item.get("record", ""), workout_type)
        if key_for_time:
            # 시간은 작을수록 좋음 -> 음수로 넣으면 큰 값이 앞으로
            return (-order, val)
        else:
            # 라운드는 클수록 좋음
            return (-order, -val)

    sorted_list = sorted(entries, key=sort_key)
    # 순위 컬럼 붙이기
    for i, row in enumerate(sorted_list, start=1):
        row["rank"] = i
    return sorted_list
