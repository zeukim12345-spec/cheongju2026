import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Cheongju 2026 WSTC Match Center", page_icon="🏆", layout="wide")

st.markdown("""
<style>
    .main-banner {
        background: linear-gradient(135deg, #0b192c 0%, #1e3e62 100%);
        padding: 24px 28px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
    }
    .banner-badge {
        background-color: #03c75a;
        color: white;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }
    .banner-title { font-size: 26px; font-weight: 800; margin: 10px 0 4px 0; }
    .banner-sub { font-size: 14px; color: #cbd5e1; }
    .vs-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
    }
    .player-name { font-size: 20px; font-weight: 800; color: #0f172a; }
    .elo-tag {
        display: inline-block;
        background-color: #f1f5f9;
        color: #475569;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 13px;
        font-weight: 600;
        margin-top: 4px;
    }
    .prob-left { font-size: 36px; font-weight: 900; color: #2563eb; margin-top: 10px; }
    .prob-right { font-size: 36px; font-weight: 900; color: #e11d48; margin-top: 10px; }
    .vs-circle {
        background-color: #0f172a;
        color: white;
        width: 44px;
        height: 44px;
        line-height: 44px;
        border-radius: 50%;
        font-weight: 800;
        margin: 45px auto 0 auto;
        text-align: center;
    }
    .pred-box {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 16px 20px;
        margin-top: 16px;
        margin-bottom: 16px;
    }
    /* 토너먼트 대진표 카드 스타일 */
    .bracket-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 14px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    .bracket-time {
        font-size: 12px;
        font-weight: 700;
        color: #64748b;
        margin-bottom: 8px;
        border-bottom: 1px solid #f1f5f9;
        padding-bottom: 4px;
    }
    .win-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-weight: 800;
        color: #0f172a;
        padding: 4px 0;
    }
    .lose-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-weight: 500;
        color: #94a3b8;
        padding: 4px 0;
    }
    .badge-win {
        background-color: #2563eb;
        color: white;
        font-size: 10px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
        margin-right: 6px;
    }
    .badge-lose {
        background-color: #e2e8f0;
        color: #64748b;
        font-size: 10px;
        font-weight: 700;
        padding: 2px 6px;
        border-radius: 4px;
        margin-right: 6px;
    }
    .badge-tbd {
        background-color: #f59e0b;
        color: white;
        font-size: 10px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 4px;
        margin-right: 6px;
    }
</style>
""", unsafe_allow_html=True)

lang = st.sidebar.radio("🌐 Language / 언어", ["English", "한국어"])
is_en = (lang == "English")
division = st.sidebar.radio("🏆 Division / 부문", ["Men", "Women"])

badge = "LIVE MATCH CENTER • CHEONGJU 2026" if is_en else "청주 2026 승부예측 & 토너먼트 센터"
title = "2026 WSF World Squash Team Championships" if is_en else "2026 세계 스쿼시 단체 선수권대회 승부예측"
sub = "Cheongju, Korea | Dec 14–19, 2026 (KST)" if is_en else "충북 청주국제스쿼시경기장 | 2026.12.14 - 12.19 (한국시간 기준)"

st.markdown(f'<div class="main-banner"><span class="banner-badge">{badge}</span><div class="banner-title">{title}</div><div class="banner-sub">{sub}</div></div>', unsafe_allow_html=True)

df_matches = pd.read_csv("matches_database.csv")
# 기존 CSV에 Time이나 Round 컬럼이 없어도 에러 나지 않도록 기본값 자동 보완
if "Time" not in df_matches.columns:
    df_matches["Time"] = "14:00 KST"
if "Round" not in df_matches.columns:
    df_matches["Round"] = "Main Draw"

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

t1, t2, t3, t4 = st.tabs(
    ["⚔️ Matchup (VS)", "🏆 Tournament Bracket", "📋 Match Logs", "➕ Add Match"]
    if is_en else
    ["⚔️ AI 승부예측 (VS)", "🏆 토너먼트 대진표 & 시간", "📋 승패 & 경기 기록", "➕ 경기 결과 입력"]
)

# --- TAB 1: 1:1 승부예측 ---
with t1:
    c1, c2 = st.columns(2)
    p1 = c1.selectbox("🔵 Player A" if is_en else "🔵 선수 A", players, index=0)
    p2 = c2.selectbox("🔴 Player B" if is_en else "🔴 선수 B", players, index=min(1, len(players)-1))

    if p1 != p2:
        r1, r2 = elos[p1], elos[p2]
        sp1 = 1 / (1 + 10 ** ((r2 - r1) / 400))
        sp2 = 1 - sp1
        p30, p31, p32 = sp1**3, 3*(sp1**3)*sp2, 6*(sp1**3)*(sp2**2)
        q30, q31, q32 = sp2**3, 3*(sp2**3)*sp1, 6*(sp2**3)*(sp1**2)
        win_prob_1 = p30 + p31 + p32
        win_prob_2 = 1.0 - win_prob_1
        w1 = round(win_prob_1 * 100, 1)
        w2 = round(100.0 - w1, 1)

        loser_pts = int(np.clip(round(11 * (min(sp1, sp2) / max(sp1, sp2))), 5, 10))
        fav_name = p1 if w1 >= w2 else p2
        all_probs = {
            f"3-0 ({p1})": p30, f"3-1 ({p1})": p31, f"3-2 ({p1})": p32,
            f"2-3 ({p2})": q32, f"1-3 ({p2})": q31, f"0-3 ({p2})": q30
        }
        most_likely_score = max(all_probs, key=all_probs.get)
        if "3-0" in most_likely_score:
            est_set_pts = f"11-{loser_pts}, 11-{max(4, loser_pts-1)}, 11-{loser_pts}"
        elif "3-1" in most_likely_score:
            est_set_pts = f"11-{loser_pts}, 9-11, 11-{loser_pts}, 11-{max(4, loser_pts-1)}"
        else:
            est_set_pts = f"11-{loser_pts}, 8-11, 11-{loser_pts}, 9-11, 11-{max(7, loser_pts)}"

        exp_pts_1 = round(win_prob_1 * 3.0, 2)
        exp_pts_2 = round(win_prob_2 * 3.0, 2)

        cl, cm, cr = st.columns([4, 1, 4])
        cl.markdown(f'<div class="vs-card"><div class="player-name">{p1}</div><div class="elo-tag">Elo: {r1:.1f}</div><div class="prob-left">{w1}%</div></div>', unsafe_allow_html=True)
        cm.markdown('<div class="vs-circle">VS</div>', unsafe_allow_html=True)
        cr.markdown(f'<div class="vs-card"><div class="player-name">{p2}</div><div class="elo-tag">Elo: {r2:.1f}</div><div class="prob-right">{w2}%</div></div>', unsafe_allow_html=True)

        st.markdown(f'<div style="margin-top:20px;width:100%;height:24px;background:#e11d48;border-radius:12px;overflow:hidden;"><div style="width:{w1}%;background:#2563eb;height:100%;"></div></div>', unsafe_allow_html=True)

        if is_en:
            st.markdown(f"""
            <div class="pred-box">
                <b>🎯 Projected Match Outcome & Point Forecast</b><br>
                • <b>Most Likely Final Score:</b> {most_likely_score}<br>
                • <b>Projected Game Points (11-pt Rally):</b> {est_set_pts} (Winner: {fav_name})<br>
                • <b>Expected Tie Contribution Points:</b> {p1} <b>{exp_pts_1} pts</b> vs {p2} <b>{exp_pts_2} pts</b>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="pred-box">
                <b>🎯 AI 예상 경기 결과 및 세트 포인트(점수) 예측</b><br>
                • <b>가장 유력한 세트 스코어:</b> {most_likely_score}<br>
                • <b>예상 세부 게임 점수 (11점제):</b> {est_set_pts} ({fav_name} 우세)<br>
                • <b>단체전 기대 승점 (3점 만점 기준):</b> {p1} <b>{exp_pts_1}점</b> vs {p2} <b>{exp_pts_2}점</b>
            </div>
            """, unsafe_allow_html=True)

        s_df = pd.DataFrame({
            "Score": [f"3-0 ({p1})", f"3-1 ({p1})", f"3-2 ({p1})", f"2-3 ({p2})", f"1-3 ({p2})", f"0-3 ({p2})"],
            "Prob (%)": [p30*100, p31*100, p32*100, q32*100, q31*100, q30*100],
            "Side": [p1, p1, p1, p2, p2, p2]
        })
        fig = px.bar(s_df, x="Score", y="Prob (%)", text_auto=".1f", color="Side", color_discrete_map={p1: "#2563eb", p2: "#e11d48"})
        fig.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig, use_container_width=True)

        h2h = df_matches[((df_matches["Winner"] == p1) & (df_matches["Loser"] == p2)) | ((df_matches["Winner"] == p2) & (df_matches["Loser"] == p1))]
        st.subheader("📜 Head-to-Head History" if is_en else "📜 실제 맞대결 전적")
        if len(h2h) > 0:
            st.dataframe(h2h, use_container_width=True)
        else:
            st.info("No direct match in DB yet." if is_en else "직접 맞대결 기록이 아직 없습니다.")
    else:
        st.warning("Please select two different players." if is_en else "서로 다른 두 선수를 선택해 주세요.")

# --- TAB 2: 토너먼트 대진표 (시간 + WIN/LOSE 배지 표시) ---
with t2:
    st.header("🏆 Knockout Tournament Bracket & Match Schedule" if is_en else "🏆 토너먼트 대진표 (경기 시간 및 승·패 표시)")
    st.caption("Dec 17–19, 2026 | Cheongju International Squash Stadium (Glass Court)" if is_en else "2026년 12월 17일(목) ~ 19일(토) | 청주국제스쿼시경기장 메인 유리코트 기준")

    def render_match_card(time_str, court_str, p_win, s_win, p_lose, s_lose, is_finished=True):
        if is_finished:
            row1 = f'<div class="win-row"><span><span class="badge-win">WIN</span>{p_win}</span><span>{s_win}</span></div>'

