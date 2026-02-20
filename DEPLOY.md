# Streamlit Cloud 배포 — 한 번에 따라 하기

## 1. GitHub에 레포 만들고 푸시

1. 브라우저에서 [github.com/new](https://github.com/new) 접속 → 로그인(계정: **bominKimm**).
2. Repository name: `lagom` (또는 원하는 이름).
3. **Create repository** 클릭.
4. 터미널에서 아래만 실행 (한 줄씩):

```bash
cd /Users/bomin/Documents/lagom
git remote add origin https://github.com/bominKimm/lagom.git
git branch -M main
git push -u origin main
```

- 레포 이름을 `lagom`이 아닌 걸로 만들었다면, `lagom` 부분만 본인 레포 주소로 바꾸면 됩니다.

---

## 2. Streamlit Cloud에서 앱 배포

1. [share.streamlit.io](https://share.streamlit.io) 접속 → **Sign in with GitHub** → **bominKimm**으로 로그인.
2. **New app** 클릭.
3. **Repository**: `bominKimm/lagom` 선택.
4. **Branch**: `main`.
5. **Main file path**: `app.py`.
6. **Advanced settings** 열고 **Secrets**에 아래를 그대로 붙여넣은 뒤, `sk-proj-...` 부분만 본인 OpenAI API 키로 바꾸기:

```toml
OPENAI_API_KEY = "sk-proj-여기에본인키붙여넣기"
LAGOM_LLM_MODEL = "gpt-4o-mini"
```

7. **Deploy** 클릭.

끝나면 해당 앱 URL로 접속해서 테스트하면 됩니다. API 키는 GitHub에 올라가지 않고, Streamlit 쪽 Secrets에만 저장됩니다.
