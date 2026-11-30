import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Cheongju 2026 WSTC Analytics", page_icon="🏆", layout="wide")

st.title("🏆 Cheongju 2026 WSF World Squash Team Championships Analytics")
st.markdown("**Official Matchup, Pool Points & Championship Prediction Engine** | *Cheongju, Republic of Korea (Dec 14–19, 2026)*")

df_matches = pd.read_csv("matches_database.csv")

def compute_dynamic_elos(matches_df, division_filter):
    sub = matches_df[matches_df["Division"] == division_filter].sort_values("Date")
    elos = {}
    K = 32
    for _, row in sub.iterrows():
        w, l = row["Winner"], row["Loser"]
        elos.setdefault(w, 2400.0)
        elos.setdefault(l, 2400.0)
        sets = str(row["Score"]).split("-")
        margin_mult = 1.25 if int(sets[1]) == 0 else (1.10 if int(sets[1]) == 1 else 1.0)
        exp_w = 1 / (1 + 10 ** ((elos[l] - elos[w]) / 400))
        delta = K * margin_mult * (1 - exp_w)
        elos[w] += delta
        elos[l] -= delta
    return elos

division = st.sidebar.radio("Select Division (Cheongju 2026)", ["Men", "Women"])
computed_elos = compute_dynamic_elos(df_matches, division)
all_players = sorted(list(computed_elos.keys()))

tab1, tab2, tab3 = st.tabs(["⚔️ 선수별 승패 & 실제 상대전적(H2H)", "📋 선수 역대 모든 공식 경기 로그", "➕ 청주 2026 실시간 경기 결과 입력"])

with tab1:
    st.header(f"Cheongju 2026 ({division}'s Division) — Head-to-Head Matchup Predictor")
    c1, c2 = st.columns(2)
    with c1:
        p1 = st.selectbox("Select Player A", all_players, index=0)
    with c2:
        p2 = st.selectbox("Select Player B", all_players, index=min(1, len(all_players)-1))

    if p1 == p2:
        st.warning("서로 다른 두 선수를 선택해 주세요.")
    else:
        r1, r2 = computed_elos[p1], computed_elos[p2]
        set_p1 = 1 / (1 + 10 ** ((r2 - r1) / 400))
        set_p2 = 1 - set_p1

        p30 = set_p1**3
        p31 = 3 * (set_p1**3) * set_p2
        p32 = 6 * (set_p1**3) * (set_p2**2)
        win_1 = p30 + p31 + p32

        q30 = set_p2**3
        q31 = 3 * (set_p2**3) * set_p1
        q32 = 6 * (set_p2**3) * (set_p1**2)
        win_2 = q30 + q31 + q32

        m1, m2 = st.columns(2)
        m1.metric(f"{p1} 예상 승률", f"{win_1*100:.1f}%", f"실전 데이터 Elo: {r1:.1f}")
        m2.metric(f"{p2} 예상 승률", f"{win_2*100:.1f}%", f"실전 데이터 Elo: {r2:.1f}")

        score_df = pd.DataFrame({
            "Match Score": [f"3-0 ({p1})", f"3-1 ({p1})", f"3-2 ({p1})", f"2-3 ({p2})", f"1-3 ({p2})", f"0-3 ({p2})"],
            "Probability (%)": [p30*100, p31*100, p32*100, q32*100, q31*100, q30*100]
        })
        fig = px.bar(score_df, x="Match Score", y="Probability (%)", text_auto=".1f", color="Probability (%)", color_continuous_scale="Blues")
        st.plotly_chart(fig, use_container_width=True)

        h2h = df_matches[
            ((df_matches["Winner"] == p1) & (df_matches["Loser"] == p2)) |
            ((df_matches["Winner"] == p2) & (df_matches["Loser"] == p1))
        ].sort_values("Date", ascending=False)

        st.subheader(f"📜 실제 역대 맞대결 전적 ({p1} vs {p2})")
        if len(h2h) > 0:
            st.dataframe(h2h, use_container_width=True)
        else:
            st.info("현재 데이터베이스에 두 선수의 직접 맞대결 기록이 없습니다. (Elo 레이팅 기반 시뮬레이션 적용)")

with tab2:
    st.header("🔍 선수별 전체 공식 경기 내용 & 점수 조회")
    selected_player = st.selectbox("조회할 선수를 선택하세요", all_players)
    player_logs = df_matches[
        (df_matches["Winner"] == selected_player) | (df_matches["Loser"] == selected_player)
    ].sort_values("Date", ascending=False)
    
    wins = len(player_logs[player_logs["Winner"] == selected_player])
    losses = len(player_logs[player_logs["Loser"] == selected_player])
    st.metric(label=f"{selected_player} 공식 전적 (DB 기준)", value=f"{wins}승 {losses}패", delta=f"현재 Elo: {computed_elos[selected_player]:.1f}")
    st.dataframe(player_logs, use_container_width=True)

with tab3:
    st.header("➕ 청주 2026 세계단체선수권 공식 경기 결과 실시간 입력")
    st.markdown("12월 14일~19일 청주 대회 현장에서 경기가 끝날 때마다 결과와 세트 점수를 입력하면 **모든 선수의 Elo와 승률이 즉시 자동 업데이트**됩니다.")
    with st.form("add_match_form"):
        f_date = st.text_input("Date (YYYY-MM-DD)", "2026-12-14")
        f_tour = st.text_input("Tournament", "2026 WSF World Team Championships (Cheongju)")
        f_div = st.selectbox("Division", ["Men", "Women"])
        f_win = st.text_input("Winner Name & Country (예: Ali Farag (EGY))")
        f_lose = st.text_input("Loser Name & Country (예: Paul Coll (NZL))")
        f_score = st.selectbox("Match Score", ["3-0", "3-1", "3-2"])
        f_sets = st.text_input("Detailed Set Scores (예: 11-8, 9-11, 11-6, 11-7)")
        submitted = st.form_submit_button("💾 공식 경기 기록 저장 및 Elo 즉시 업데이트")
        if submitted and f_win and f_lose:
            new_row = pd.DataFrame([[f_date, f_tour, f_div, f_win, f_lose, f_score, f_sets]], columns=df_matches.columns)
            df_matches = pd.concat([df_matches, new_row], ignore_index=True)
            df_matches.to_csv("matches_database.csv", index=False)
            st.success("경기 기록이 저장되었습니다! 새로고침(Cmd+R)하면 새 점수가 즉시 반영됩니다.")
