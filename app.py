import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Cheongju 2026 WSTC Match Center", page_icon="🏆", layout="wide")

lang = st.sidebar.radio("🌐 Language / 언어", ["한국어", "English"])
is_en = (lang == "English")
division = st.sidebar.radio("🏆 Division / 부문", ["Men", "Women"])

df_matches = pd.read_csv("matches_database.csv")
if "Time" not in df_matches.columns:
    df_matches["Time"] = "14:00"

def compute_elos_and_stats(df, div):
    sub = df[df["Division"] == div].sort_values("Date")
    elos = {}
    pts_for, pts_against = {}, {}
    for _, r in sub.iterrows():
        w, l = r["Winner"], r["Loser"]
        elos.setdefault(w, 2400.0)
        elos.setdefault(l, 2400.0)
        pts_for.setdefault(w,)
        pts_against.setdefault(w,)
        pts_for.setdefault(l,)
        pts_against.setdefault(l,)

        for s in str(r["Set_Scores"]).split(","):
            if "-" in s:
                parts_s = [x.strip() for x in s.split("-")[:2]]
                if len(parts_s) == 2 and parts_s.isdigit() and parts_s.isdigit():
                    p_w, p_l = int(parts_s), int(parts_s)
                    pts_for[w].append(p_w)
                    pts_against[w].append(p_l)
                    pts_for[l].append(p_l)
                    pts_against[l].append(p_w)

        sc_str = str(r["Score"])
        mult = 1.35 if sc_str.endswith("-0") else (1.15 if sc_str.endswith("-1") else 1.0)
        exp_w = 1 / (1 + 10 ** ((elos[l] - elos[w]) / 300))
        elos[w] += 48 * mult * (1 - exp_w)
        elos[l] -= 48 * mult * (1 - exp_w)

    avg_diff = {p: (np.mean(pts_for[p]) - np.mean(pts_against[p])) if pts_for[p] else 0.0 for p in elos}
    return elos, avg_diff

elos, avg_diff = compute_elos_and_stats(df_matches, division)
players = sorted(list(elos.keys()))

with st.container(border=True):
    st.caption("Cheongju 2026 • Official Match Center (Pre-Tournament)" if is_en else "2026 청주 세계 스쿼시 단체 선수권대회 공식 데이터 (개막 전 프리뷰)")
    st.title("🏆 World Team Championships Match Center" if is_en else "🏆 승부예측 & 토너먼트 매치센터")
    st.write("Dec 14–19, 2026 | Cheongju International Squash Stadium" if is_en else "2026.12.14(월) - 12.19(토) | 충북 청주국제스쿼시경기장")

main_col, right_col = st.columns((7, 3))

with main_col:
    nav = st.radio(
        "메뉴",
        ["📅 일정 및 토너먼트", "⚔️ 1:1 매치업 예측", "📋 전체 경기 기록", "➕ 경기 결과 입력"]
        if not is_en else
        ["📅 Schedule & Bracket", "⚔️ Head-to-Head", "📋 Match Logs", "➕ Add Result"],
        horizontal=True,
        label_visibility="collapsed"
    )

    if "일정" in nav or "Schedule" in nav:
        day = st.radio(
            "날짜",
            ["12.14(월) 조별리그", "12.15(화) 조별리그", "12.16(수) 조별리그", "12.17(목) 8강", "12.18(금) 4강", "12.19(토) 결승"],
            horizontal=True,
            label_visibility="collapsed"
        )

        def show_upcoming(tm, rnd, t1, p1, t2, p2, est_sc="VS"):
            with st.container(border=True):
                status = "⏰ 경기 예정 (개막 전)" if not is_en else "⏰ UPCOMING"
                st.caption(f"{tm} KST  |  {rnd}  •  {status}")
                c_left, c_mid, c_right = st.columns((4, 2, 4))
                p1_txt = f"예상 승률 `{p1}%`" if (not is_en and p1 != "-") else (f"Win Prob `{p1}%`" if p1 != "-" else "대진 미정 (TBD)")
                p2_txt = f"예상 승률 `{p2}%`" if (not is_en and p2 != "-") else (f"Win Prob `{p2}%`" if p2 != "-" else "대진 미정 (TBD)")
                c_left.markdown(f"**{t1}**  \n{p1_txt}")
                c_mid.markdown(f"### {est_sc}")
                c_right.markdown(f"**{t2}**  \n{p2_txt}")

        if "8강" in day:
            show_upcoming("13:00", "Quarterfinal 1 • Glass Court", "Pool A 1st (조 1위)", "-", "Pool H 2nd (조 2위)", "-", "VS")
            show_upcoming("15:00", "Quarterfinal 2 • Glass Court", "Pool D 1st (조 1위)", "-", "Pool E 2nd (조 2위)", "-", "VS")
            show_upcoming("17:00", "Quarterfinal 3 • Glass Court", "Pool C 1st (조 1위)", "-", "Pool F 2nd (조 2위)", "-", "VS")
            show_upcoming("19:00", "Quarterfinal 4 • Glass Court", "Pool B 1st (조 1위)", "-", "Pool G 2nd (조 2위)", "-", "VS")
        elif "4강" in day:
            show_upcoming("16:00", "Semifinal 1 • Glass Court", "QF 1 Winner", "-", "QF 2 Winner", "-", "VS")
            show_upcoming("18:30", "Semifinal 2 • Glass Court", "QF 3 Winner", "-", "QF 4 Winner", "-", "VS")
        elif "결승" in day:
            show_upcoming("16:00", "Championship Final • Main Glass Court", "SF 1 Winner", "-", "SF 2 Winner", "-", "VS")
        else:
            st.info("공식 조 추첨(Pool Draw) 발표 후 실제 조별 대진이 업데이트됩니다. (현재 시드 기반 주요 매치업 프리뷰)" if not is_en else "Official Pool Draw matchups will update upon WSF release. (Top-seed preview)")
            show_upcoming("11:00", "Pool Stage • Glass Court", "Egypt (EGY)", 92, "Japan (JPN)", 8, "VS")
            show_upcoming("14:00", "Pool Stage • Glass Court", "Republic of Korea (KOR)", 61, "Canada (CAN)", 39, "VS")
            show_upcoming("18:00", "Pool Stage • Glass Court", "England (ENG)", 75, "USA (USA)", 25, "VS")

    elif "매치업" in nav or "Head-to-Head" in nav:
        c1, c2 = st.columns(2)
        p1 = c1.selectbox("Player A" if is_en else "선수 A", players, index=0)
        p2 = c2.selectbox("Player B" if is_en else "선수 B", players, index=min(1, len(players)-1))
        if p1 != p2:
            r1, r2 = elos[p1], elos[p2]
            rating_diff = (r1 - r2) + (avg_diff[p1] - avg_diff[p2]) * 12.0
            sp1 = float(np.clip(1 / (1 + 10 ** (-rating_diff / 320)), 0.10, 0.90))
            sp2 = 1.0 - sp1

            p30, p31, p32 = sp1**3, 3*(sp1**3)*sp2, 6*(sp1**3)*(sp2**2)
            w1 = round((p30 + p31 + p32) * 100, 1)
            w2 = round(100.0 - w1, 1)

            # 승률 격차에 따라 3:0, 3:1, 3:2 현실적으로 분기
            fav_prob = max(w1, w2)
            p1_wins = (w1 >= w2)
            if fav_prob >= 74.0:
                s_win, s_lose = 3, 0
            elif fav_prob >= 57.5:
                s_win, s_lose = 3, 1
            else:
                s_win, s_lose = 3, 2

            esc = f"{s_win} : {s_lose}" if p1_wins else f"{s_lose} : {s_win}"

            # 스쿼시 실제 11점제(2점 차 듀스 규칙) 세부 점수 생성
            lose_base = int(np.clip(round(11 - (fav_prob - 50) * 0.14), 5, 10))
            def w_set(b):
                return "12-10" if b >= 10 else f"11-{b}"
            def l_set(b):
                return "10-12" if b >= 9 else f"{min(9, b+1)}-11"

            if s_lose == 0:
                epts = f"{w_set(lose_base)}, {w_set(max(4, lose_base-1))}, {w_set(lose_base)}"
            elif s_lose == 1:
                epts = f"{w_set(lose_base)}, {l_set(lose_base)}, {w_set(max(5, lose_base-1))}, {w_set(lose_base)}"
            else:
                epts = f"{w_set(lose_base)}, {l_set(lose_base)}, {w_set(min(10, lose_base+1))}, {l_set(lose_base)}, 12-10"

            with st.container(border=True):
                m1, m2, m3 = st.columns((4, 3, 4))
                m1.metric(p1, f"{w1}%", f"Elo {r1:.0f}")
                m2.metric("예상 스코어" if not is_en else "Projected", esc, epts)
                m3.metric(p2, f"{w2}%", f"Elo {r2:.0f}")

            h2h = df_matches[((df_matches["Winner"] == p1) & (df_matches["Loser"] == p2)) | ((df_matches["Winner"] == p2) & (df_matches["Loser"] == p1))]
            if len(h2h) > 0:
                st.dataframe(h2h, use_container_width=True)

    elif "기록" in nav or "Logs" in nav:
        sp = st.selectbox("Player" if is_en else "선수 선택", players)
        logs = df_matches[(df_matches["Winner"] == sp) | (df_matches["Loser"] == sp)].sort_values("Date", ascending=False).copy()
        logs["Result"] = np.where(logs["Winner"] == sp, "🔵 WIN", "⚪ LOSE")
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
    with st.container(border=True):
        st.subheader("🏆 파워 랭킹" if not is_en else "🏆 Power Ranking")
        st.caption("개막 전 공식 전적 기반 Elo 순위" if not is_en else "Pre-Tournament Elo Ranking")
        rank_df = pd.DataFrame(list(elos.items()), columns=["Player", "Elo"]).sort_values("Elo", ascending=False).reset_index(drop=True)
        rank_df.index = rank_df.index + 1
        rank_df["Elo"] = rank_df["Elo"].round(0).astype(int)
        st.dataframe(rank_df.head(10), use_container_width=True)

