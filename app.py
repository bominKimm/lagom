"""
Lagom Training 관리자 페이지 - 운동 기록 사진 업로드 → 테이블 추출 & 순위 보기
"""
from pathlib import Path
from dotenv import load_dotenv

# 프로젝트 루트의 .env 로드 (streamlit run 시 cwd가 달라도 동작하도록)
_env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(_env_path)

import streamlit as st
import pandas as pd
from lib.llm import extract_record_table_from_image
from lib.ranking import sort_ranked
from lib.storage import load_sessions, save_session, load_default_ranking
from lib.name_correct import load_members, correct_entries

st.set_page_config(page_title="Lagom Training 기록 관리", layout="wide", page_icon="images/lagom_emoji.png")

WORKOUT_TYPES = ["For Time", "AMRAP", "EMOM"]

# 세션 상태
if "extracted_table" not in st.session_state:
    st.session_state.extracted_table = None
if "pending_review" not in st.session_state:
    st.session_state.pending_review = None
if "workout_type" not in st.session_state:
    st.session_state.workout_type = "For Time"

# 사이드바: 로고 + 사진 업로드 + 오늘의 운동 유형
with st.sidebar:
    try:
        st.image("images/lagom_logo.png", width=225)
    except Exception:
        pass
    st.header("⭐️ 오늘의 기록 등록 ⭐️")
    uploaded = st.file_uploader("📥 기록 사진 업로드", type=["png", "jpg", "jpeg"], help="칠판/화면에 쓴 기록 사진을 올려주세요.")
    workout_type = st.radio("🏋️ 오늘의 운동 유형", WORKOUT_TYPES, index=0, horizontal=True)
    submit = st.button("제출")

if submit and uploaded:
    with st.spinner("이미지에서 기록을 추출하는 중..."):
        try:
            raw = extract_record_table_from_image(
                uploaded.read(),
                member_names=load_members(),
            )
            st.session_state.workout_type = workout_type
            ranked = sort_ranked(raw, workout_type)
            # members.txt 기준으로 손글씨 이름 → 풀네임(성 포함) 반영
            members = load_members()
            if members:
                ranked = correct_entries(ranked, members)
            for e in ranked:
                e.pop("_name_matched", None)
            st.session_state.pending_review = ranked
            st.session_state.extracted_table = None
            st.success("추출 완료. 아래 표에서 이름을 확인·수정한 뒤 '확정 및 저장'을 눌러 주세요.")
        except Exception as e:
            st.error(f"추출 실패: {e}")
            st.session_state.pending_review = None

# 메인: 탭 — 오늘 기록(테이블) / 순위
tab1, tab2 = st.tabs(["오늘의 기록 🗓️", "순위 🥇🥈🥉"])

with tab1:
    st.subheader("오늘의 기록 🗓️")
    pending = st.session_state.pending_review
    saved = st.session_state.extracted_table

    if pending is not None:
        # 검토 단계: 편집 가능 테이블 + 확정 및 저장 (저장 시 순위 탭에 반영)
        st.caption("이름이 잘못 인식되었으면 직접 수정한 뒤 확정해 주세요.")
        df = pd.DataFrame(pending)
        df = df[["rank", "name", "record", "difficulty"]]
        df.columns = ["순위", "이름", "기록", "운동 수행 난이도"]
        edited_df = st.data_editor(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={"순위": st.column_config.NumberColumn(format="%d", disabled=True)},
            key="review_editor",
        )
        if st.button("확정 및 저장"):
            rows = edited_df.to_dict("records")
            new_entries = [
                {"name": str(r["이름"]).strip(), "record": str(r["기록"]), "difficulty": str(r["운동 수행 난이도"]).strip().upper()}
                for r in rows
            ]
            for e in new_entries:
                if e["difficulty"] not in ("AD", "FN", "WN"):
                    e["difficulty"] = "FN"
            wt = st.session_state.workout_type
            final = sort_ranked(new_entries, wt)
            save_session(wt, final)
            st.session_state.extracted_table = final
            st.session_state.pending_review = None
            st.success("저장되었습니다. 순위 탭에서 확인할 수 있습니다.")
            st.rerun()
    elif saved:
        # 저장된 테이블도 members.txt 풀네임으로 표시
        to_show = correct_entries([e.copy() for e in saved], load_members())
        for e in to_show:
            e.pop("_name_matched", None)
        df = pd.DataFrame(to_show)
        df = df[["rank", "name", "record", "difficulty"]]
        df.columns = ["순위", "이름", "기록", "운동 수행 난이도"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("왼쪽에서 기록 사진을 업로드하고 오늘의 운동 유형을 선택한 뒤 제출해 주세요.")

with tab2:
    st.subheader("순위")
    # 항상 default 명단(샘플 이미지 41명) + 확정·저장으로 추가된 세션만 표시
    default_entries = [e.copy() for e in load_default_ranking()]
    saved_entries = []
    for s in load_sessions():
        saved_entries.extend([e.copy() for e in s["entries"]])
    all_entries = default_entries + saved_entries
    if not all_entries:
        st.info("기본 명단이 없습니다. data/default_ranking.json을 확인해 주세요.")
    else:
        workout_type = "For Time"
        ranked = sort_ranked(all_entries, workout_type)
        to_show = correct_entries(ranked, load_members())
        for e in to_show:
            e.pop("_name_matched", None)
        df = pd.DataFrame(to_show)
        df = df[["rank", "name", "record", "difficulty"]]
        df.columns = ["순위", "이름", "기록", "운동 수행 난이도"]
        st.dataframe(df, use_container_width=True, hide_index=True)
        if saved_entries:
            st.caption("위 목록: 기본 명단 + 확정 및 저장으로 반영된 기록입니다.")
