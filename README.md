# Lagom Training 관리자 페이지

체육관 회원 운동 기록을 칠판 사진에서 추출해 테이블로 보여주고, 누적 순위를 확인하는 Streamlit 앱입니다.

## 기능

- **오늘의 기록**: 칠판/화면에 손으로 쓴 기록 사진을 업로드하면 LLM으로 "이름 | 기록 | 운동 수행 난이도"를 추출해 테이블로 표시
- **운동 유형 선택**: For Time / AMRAP / EMOM 중 선택 후 제출 (순위 계산 방식 반영)
- **순위 규칙**: 난이도 AD > FN > WN 우선, 그 다음 For Time은 시간 짧을수록, AMRAP/EMOM은 라운드 많을수록 상위
- **누적 순위**: 저장된 세션별로 순위 테이블 확인 (여러 코치가 올린 기록이 모두 저장됨)

## 설정

1. Conda 가상환경 `lagom` 활성화 후 의존성 설치:
   ```bash
   conda activate lagom
   python -m pip install -r requirements.txt
   ```
2. LLM API 키 설정: 프로젝트 루트의 `.env` 파일에 OpenAI API 키를 넣으세요.
   ```
   OPENAI_API_KEY=your-key-here
   ```
   선택 사항: `LAGOM_LLM_MODEL=gpt-4o-mini` (기본값: gpt-4o)
3. 앱 실행:
   ```bash
   streamlit run app.py
   ```

## 프로젝트 구조

- `app.py` — Streamlit 메인 (업로드, 탭: 오늘 기록 / 순위)
- `prompts/extract_record_table.yaml` — 이미지 → 테이블 추출용 LLM 프롬프트
- `lib/prompts.py` — YAML 프롬프트 로드
- `lib/llm.py` — LLM API 호출 (이미지 + 프롬프트 → JSON)
- `lib/ranking.py` — 난이도·기록 기준 순위 정렬
- `lib/storage.py` — 세션 기록 JSON 저장 (`data/records.json`)
- `data/` — 기록 저장 디렉터리 (자동 생성)
- `data/members.txt` — 등록 회원 이름 목록 (한 줄에 한 이름). 있으면 추출된 이름을 유사한 회원명으로 자동 보정. `#` 줄은 주석.

## Streamlit Cloud 배포 (API 키 노출 없이)

1. **GitHub에 올리기**  
   `.env`는 `.gitignore`에 있어서 **저장소에는 올라가지 않습니다.** API 키는 GitHub에 올리지 마세요.

2. **Streamlit Cloud에서 Secrets 설정**  
   [share.streamlit.io](https://share.streamlit.io) → 앱 선택 → **Settings** → **Secrets**에 아래처럼 넣으세요.
   ```toml
   OPENAI_API_KEY = "sk-proj-..."
   LAGOM_LLM_MODEL = "gpt-4o-mini"
   ```
   이 값은 브라우저에만 입력하고, GitHub에는 절대 커밋하지 않습니다. 배포 시 이 환경 변수로 동작합니다.

3. **저장소**  
   GitHub 계정 `bominKimm`으로 연결한 뒤, 이 레포를 선택해 배포하면 됩니다.

4. **참고**  
   `data/records.json`은 `.gitignore`에 있어 배포 서버에서는 비어 있는 상태로 시작합니다. `data/default_ranking.json`, `data/members.txt`는 레포에 포함해 두면 배포 시 그대로 사용됩니다.

## 추후 확장

- 회원별 데일리 기록 축적, 출석 빈도, 운동 난이도·최종 순위 페이지
- DB 연동으로 회원별 기록 영구 저장
