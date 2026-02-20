"""프로젝트 prompts 폴더의 YAML 프롬프트 로드."""
from pathlib import Path
import yaml

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str) -> dict:
    """prompts/{name}.yaml 을 로드해 dict 반환. system, user 키 포함."""
    path = PROMPTS_DIR / f"{name}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Prompt not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data
