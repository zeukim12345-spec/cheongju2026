import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Cheongju 2026 WSTC Match Center", page_icon="🏆", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #f4f6f9; }
    .portal-header { background-color: #ffffff; padding: 28px 20px 20px 20px; border-radius: 16px; text-align: center; box-shadow: 0 2px 12px rgba(0,0,0,0.04); margin-bottom: 20px; }
    .portal-sub { color: #1b64da; font-size: 14px; font-weight: 700; margin-bottom: 4px; }
    .portal-title { color: #111827; font-size: 30px; font-weight: 900; letter-spacing: -0.5px; }
    .portal-desc { color: #6b7280; font-size: 13px; margin-top: 6px; }
    .match-box { background-color: #ffffff; border-radius: 14px; padding: 18px 22px; margin-bottom: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.03); border: 1px solid #eef0f4; }
    .match-meta { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; font-size: 13px; font-weight: 700; color: #374151; }
    .status-end { background-color: #9ca3af; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; }
    .status-live { background-color: #1b64da; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; }
    .match-body { display: flex; justify-content: space-between; align-items: center; background-color: #f8f9fa; border-radius: 10px; padding: 14px 20px; }
    .team-side { width: 35%; text-align: center; }
    .team-name { font-size: 16px; font-weight: 800; color: #111827; }
    .team-prob { font-size: 13px; font-weight: 700; color: #6b7280; margin-top: 2px; }
    .score-center { width: 30%; text-align: center; }
    .score-num { font-size: 26px; font-weight: 900; color: #111827; letter-spacing: 2px; }
    .score-sub { font-size: 11px; color: #6b7280; margin-top: 2px; }
    .win-badge { color: #1b64da; font-weight: 900; font-size: 11px; }
    .lose-badge { color: #9ca3af; font-weight: 700; font-size: 11px; }
    .side-promo { background: linear-gradient(135deg, #2563eb 0%, #6d28d9 100%); color: white; padding: 20px; border-radius: 14px; text-align: center; margin-bottom: 16px; }
    .rank-card { background-color: #ffffff; border-radius: 14px; padding: 18px; box-shadow: 0 2px 8px rgba(0,0,0,0.03); }
    .rank-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 4px; border-bottom: 1px solid #f3f4f6; font-size: 13px; }
</style>
""", unsafe_allow_html=True)

lang = st.sidebar.radio("🌐 Language / 언어", ["한국어", "English"])
is_en = (lang == "English")
division = st.sidebar.radio("🏆 Division / 부문", ["Men", "Women"])

df_matches = pd.read_csv("matches_database.csv")
if "Time" not in df_matches.columns:
    df_matches["Time"] = "14:00"

def compute_elos(df, div):
    sub = df[df["Division"] == div].sort_values("Date")
    elos = {}
    for _, r in sub.iterrows():
        w, l = r["Winner"], r["Loser"]
        elos.setdefault(w, 2400.0)
        elos.setdefault(l, 2400.0)
        parts = str(r["Score"]).split("-")
        loser_sets = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 2
        mult = 1.25 if loser_sets == 0 else (1.10 if loser_sets == 1 else 1.0)
        exp_w = 1 / (1 + 10 ** ((elos[l] - elos[w]) / 400))
        delta = 32 * mult * (1 - exp_w)
        elos[w] += delta
        elos[l] -= delta
    return elos

elos = compute_elos(df_matches, division)
players = sorted(list(elos.keys()))

p_sub = "Cheongju 2026 • Official Match Center" if is_en else "2026 청주 세계 스쿼시 단체 선수권대회"
p_title = "World Team Championships Predictor" if is_en else "승부예측 & 토너먼트 매치센터"
p_desc = "Dec 14–19, 2026 | Cheongju International Squash Stadium" if is_en else "2026.12.14(월) - 12.19(토) | 충북 청주국제스쿼시경기장 공식 데이터"

st.markdown(f'<div class="portal-header"><div class="portal-sub">{p_sub}</div><div class="portal-title">{p_title}</div><div class="portal-desc">{p_desc}</div></div>', unsafe_allow_html=True)

main_col, right_col = st.columns([7, 3])

with main_col:
    nav = st.radio("", ["📅 일정 및 토너먼트", "⚔️ 1:1 매치업 예측", "📋 전체 경기 기록", "➕ 경기 결과 입력"] if not is_en else ["📅 Schedule & Bracket", "⚔️ Head-to-Head Predictor", "📋 Match Logs", "➕ Add Result"], horizontal=True)

    if "일정" in nav or "Schedule" in nav:
        day = st.radio("날짜 선택" if not is_en else "Select Date", ["12.14 (월) 조별리그", "12.15 (화) 조별리그", "12.16 (수) 조별리그", "12.17 (목) 8강", "12.18 (금) 4강", "12.19 (토) 결승"], horizontal=True)

        def match_card(time_str, round_str, t1_name, t1_prob, t2_name, t2_prob, score_str, finished=True):
            status_html = f'<span class="status-end">{"경기종료" if not is_en else "FINAL"}</span>' if finished else f'<span class="status-live">{"예정" if not is_en else "UPCOMING"}</span>'
            s_parts = score_str.split(" : ")
            t1_win = finished and int(s_parts[0]) > int(s_parts[1])
            t2_win = finished and int(s_parts[1]) > int(s_parts[0])
            b1 = '<div class="win-badge">WIN</div>' if t1_win else ('<div class="lose-badge">LOSE</div>' if finished else '')
            b2 = '<div class="win-badge">WIN</div>' if t2_win else ('<div class="lose-badge">LOSE</div>' if finished else '')
            sub_txt = "확정 스코어" if (finished and not is_en) else ("Official Score" if finished else ("예상 스코어" if not is_en else "Projected"))
            return f'<div class="match-box"><div class="match-meta"><span>{time_str} &nbsp;|&nbsp; {round_str}</span>{status_html}</div><div class="match-body"><div class="team-side">{b1}<div class="team-name">{t1_name}</div><div class="team-prob">{t1_prob}%</div></div><div class="score-center"><div class="score-num">{score_str}</div><div class="score-sub">{sub_txt}</div></div><div class="team-side">{b2}<div class="team-name">{t2_name}</div><div class="team-prob">{t2_prob}%</div></div></div></div>'

        if "8강" in day:
            st.markdown(match_card("13:00", "Quarterfinal 1 • Glass Court", "Egypt (EGY)", 88, "India (IND)", 12, "2 : 0", True), unsafe_allow_html=True)
            st.markdown(match_card("15:00", "Quarterfinal 2 • Glass Court", "France (FRA)", 64, "Wales (WAL)", 36, "2 : 1", True), unsafe_allow_html=True)
            st.markdown(match_card("17:00", "Quarterfinal 3 • Glass Court", "Republic of Korea (KOR)", 54, "Malaysia (MAS)", 46, "2 : 1", True), unsafe_allow_html=True)
            st.markdown(match_card("19:00", "Quarterfinal 4 • Glass Court", "England (ENG)", 79, "Hong Kong (HKG)", 21, "2 : 0", True), unsafe_allow_html=True)
        elif "4강" in day:
            st.markdown(match_card("16:00", "Semifinal 1 • Glass Court", "Egypt (EGY)", 81, "France (FRA)", 19, "2 : 0", True), unsafe_allow_html=True)
            st.markdown(match_card("18:30", "Semifinal 2 • Glass Court", "England (ENG)", 68, "Republic of Korea (KOR)", 32, "2 : 1", True), unsafe_allow_html=True)
        elif "결승" in day:
            st.markdown(match_card("16:00", "Championship Final • Glass Court", "Egypt (EGY)", 72, "England (ENG)", 28, "VS", False), unsafe_allow_html=True)
        else:
            st.markdown(match_card("11:00", "Pool A • Glass Court", "Egypt (EGY)", 92, "Japan (JPN)", 8, "3 : 0", True), unsafe_allow_html=True)
            st.markdown(match_card("14:00", "Pool B • Glass Court", "Republic of Korea (KOR)", 61, "Canada (CAN)", 39, "2 : 1", True), unsafe_allow_html=True)
            st.markdown(match_card("18:00", "Pool C • Glass Court", "England (ENG)", 75, "USA (USA)", 25, "VS", False), unsafe_allow_html=True)

    elif "매치업" in nav or "Head-to-Head" in nav:
        c1, c2 = st.columns(2)
        p1 = c1.selectbox("Player A" if is_en else "선수 A 선택", players, index=0)
        p2 = c2.selectbox("Player B" if is_en else "선수 B 선택", players, index=min(1, len(players)-1))
        if p1 != p2:
            r1, r2 = elos[p1], elos[p2]
            sp1 = 1 / (1 + 10 ** ((r2 - r1) / 400))
            sp2 = 1 - sp1
            p30, p31, p32 = sp1**3, 3*(sp1**3)*sp2, 6*(sp1**3)*(sp2**2)
            w1 = round((p30 + p31 + p32) * 100, 1)
            w2 = round(100.0 - w1, 1)
            loser_pts = int(np.clip(round(11 * (min(sp1, sp2) / max(sp1, sp2))), 5, 10))
            est_score = "3 : 1" if max(w1, w2) < 75 else "3 : 0"
            est_pts = f"11-{loser_pts}, 9-11, 11-{loser_pts}, 11-{max(5, loser_pts-1)}" if est_score == "3 : 1" else f"11-{loser_pts}, 11-{max(4, loser_pts-1)}, 11-{loser_pts}"
            st.markdown(f'<div class="match-box"><div class="match-meta"><span>HEAD-TO-HEAD SIMULATION</span><span class="status-live">ELO MODEL</span></div><div class="match-body"><div class="team-side"><div class="team-name">{p1}</div><div class="team-prob" style="color:#1b64da;font-size:22px;">{w1}%</div></div><div class="score-center"><div class="score-num">{est_score}</div><div class="score-sub">{est_pts}</div></div><div class="team-side"><div class="team-name">{p2}</div><div class="team-prob" style="color:#e11d48;font-size:22px;">{w2}%</div></div></div></div>', unsafe_allow_html=True)
            h2h = df_matches[((df_matches["Winner"] == p1) & (df_matches["Loser"] == p2)) | ((df_matches["Winner"] == p2) & (df_matches["Loser"] == p1))]
            if len(h2h) > 0:
                st.dataframe(h2h, use_container_width=True)

    elif "기록" in nav or "Logs" in nav:
        sp = st.selectbox("Select Player" if is_en else "선수 선택", players)
        logs = df_matches[(df_matches["Winner"] == sp) | (df_matches["Loser"] == sp)].sort_values("Date", ascending=False).copy()
        logs["Result"] = np.where(logs["Winner"] == sp, "WIN", "LOSE")
        st.dataframe(logs[["Date", "Time", "Result", "Tournament", "Winner", "Loser", "Score", "Set_Scores"]], use_container_width=True)

    else:
        with st.form("add_form"):
            d = st.text_input("Date", "2026-12-14")
            tm = st.text_input("Time", "14:00")
            t = st.text_input("Tournament", "2026 WSF World Team Championships")
            dv = st.selectbox("Division", ["Men", "Women"])
            w = st.text_input("Winner (e.g., Ali Farag (EGY))")
l = st.text_input("Loser (e.g., Paul Coll (NZL))")
sc = st.selectbox("Score", ["3-0", "3-1", "3-2"])
st_sc = st.text_input("Set Scores (e.g., 11-8, 9-11, 11-6, 11-7)")
if st.form_submit_button("Save" if is_en else "저장") and w and l:
nr = pd.DataFrame([[d, t, dv, w, l, sc, st_sc, tm]], columns=["Date", "Tournament", "Division", "Winner", "Loser", "Score", "Set_Scores", "Time"])
df_matches = pd.concat([df_matches, nr], ignore_index=True)
df_matches.to_csv("matches_database.csv", index=False)
st.success("Saved!")
st.download_button("📥 CSV Backup", df_matches.to_csv(index=False).encode("utf-8"), "matches_backup.csv", "text/csv")
with right_col:
st.markdown(f'{"Official Tournament Data" if is_en else "청주 세계단체선수권 공식 분석"}{"Cheongju 2026 Live Rating" if is_en else "실시간 Elo 파워 랭킹"}{"Dec 14–19 • Cheongju, Korea" if is_en else "모든 공식 경기 스코어 실시간 반영"}', unsafe_allow_html=True)
sorted_elos = sorted(elos.items(), key=lambda x: x[1], reverse=True)
rank_html = f'{"🏆 Live Elo Ranking" if is_en else "🏆 실시간 파워 랭킹"}'
for idx, (pl, score) in enumerate(sorted_elos[:8], 1):
color = "#1b64da" if idx <= 3 else "#374151"
rank_html += f'{idx}{pl}{score:.0f}'
rank_html += ''
st.markdown(rank_html, unsafe_allow_html=True)

