import os

# 在載入 streamlit 之前，自動建立設定檔
os.makedirs(".streamlit", exist_ok=True)
config_path = ".streamlit/config.toml"

if not os.path.exists(config_path):
    with open(config_path, "w", encoding="utf-8") as f:
        f.write('[theme]\nbase = "dark"\n')  # 可改為 "light" 或 "dark"

import requests
import streamlit as st

st.set_page_config(page_title="給妳的小問題 ✨", page_icon="💌", layout="centered")

# 貼上你從 Google Apps Script 複製的網頁應用程式網址（結尾為 /exec）
WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbwQIgaAu5CEhDVhUH_KO0BOlNPU8joXuPRz4I9Sw2urL77fWK5qLox04zVW2PWAV91c/exec"

def save_to_sheet(user_name, refuse_count, q1, q2, q3, final_choice, public_choice=""):
    if not WEBHOOK_URL or "你的專屬網址" in WEBHOOK_URL or WEBHOOK_URL == "https://google.com":
        return
    try:
        payload = {
            "user_name": user_name,
            "refuse_count": refuse_count,
            "q1": q1,
            "q2": q2,
            "q3": q3,
            "final_choice": final_choice,
            "public_choice": public_choice,
        }
        requests.post(WEBHOOK_URL, json=payload, timeout=5)
    except Exception:
        pass

# 初始化分頁狀態：0=開場詢問, 1=輸入姓名, 2=第一題, 3=第二題, 4=第三題, 5=最終關係提問
if "step" not in st.session_state:
    st.session_state.step = 0
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "intro_refuse" not in st.session_state:
    st.session_state.intro_refuse = 0
if "ans_q1" not in st.session_state:
    st.session_state.ans_q1 = ""
if "ans_q2" not in st.session_state:
    st.session_state.ans_q2 = ""
if "ans_q3" not in st.session_state:
    st.session_state.ans_q3 = 90
if "relation_choice" not in st.session_state:
    st.session_state.relation_choice = None
if "public_submitted" not in st.session_state:
    st.session_state.public_submitted = False

shrink_scale = max(0.25, 1.0 - st.session_state.intro_refuse * 0.18)

# 動態星空背景（多層星星緩慢飄動 + 閃爍 + 流星動畫）+ 手機版優化 CSS
st.markdown(
    f"""
    <style>
    #MainMenu, footer, header {{
        visibility: hidden;
    }}
    .stApp {{
        background: radial-gradient(ellipse at bottom, #1b2749 0%, #090d16 100%);
        color: #f1f5f9;
        overflow-x: hidden;
    }}
    /* 動態星空容器（固定在最底層，不影響按鈕點擊） */
    .starfield {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 0;
        overflow: hidden;
    }}
    /* 遠景小星星：緩慢向上飄移 + 微弱閃爍 */
    .stars-layer-1 {{
        position: absolute;
        width: 200%;
        height: 200%;
        background-image:
            radial-gradient(1px 1px at 20px 30px, #ffffff, rgba(0,0,0,0)),
            radial-gradient(1px 1px at 40px 70px, rgba(255,255,255,0.8), rgba(0,0,0,0)),
            radial-gradient(1.5px 1.5px at 90px 40px, #e2e8f0, rgba(0,0,0,0)),
            radial-gradient(1px 1px at 160px 120px, #ffffff, rgba(0,0,0,0));
        background-repeat: repeat;
        background-size: 200px 200px;
        animation: starDrift 60s linear infinite, twinkle 4s ease-in-out infinite alternate;
    }}
    /* 近景亮星星：稍快飄移形成景深視差 */
    .stars-layer-2 {{
        position: absolute;
        width: 200%;
        height: 200%;
        background-image:
            radial-gradient(2px 2px at 50px 80px, #bae6fd, rgba(0,0,0,0)),
            radial-gradient(2px 2px at 130px 150px, #ffffff, rgba(0,0,0,0)),
            radial-gradient(1.5px 1.5px at 210px 60px, #fde68a, rgba(0,0,0,0));
        background-repeat: repeat;
        background-size: 280px 280px;
        animation: starDrift 38s linear infinite, twinkle 3s ease-in-out infinite alternate-reverse;
        opacity: 0.75;
    }}
    /* 偶爾劃過的流星 */
    .shooting-star {{
        position: absolute;
        top: 15%;
        left: 75%;
        width: 120px;
        height: 1.5px;
        background: linear-gradient(90deg, rgba(255,255,255,0.9), transparent);
        transform: rotate(-35deg);
        opacity: 0;
        animation: shoot 7s ease-in-out infinite;
    }}
    @keyframes starDrift {{
        from {{ transform: translate3d(0, 0, 0); }}
        to {{ transform: translate3d(-200px, -200px, 0); }}
    }}
    @keyframes twinkle {{
        0% {{ opacity: 0.55; }}
        100% {{ opacity: 1; }}
    }}
    @keyframes shoot {{
        0%, 82% {{
            opacity: 0;
            transform: translate3d(0, 0, 0) rotate(-35deg);
        }}
        86% {{
            opacity: 1;
        }}
        95%, 100% {{
            opacity: 0;
            transform: translate3d(-380px, 260px, 0) rotate(-35deg);
        }}
    }}
    .block-container {{
        position: relative;
        z-index: 1;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }}
    h1, h2, h3, p, label, .stMarkdown, .stCaption {{
        color: #f1f5f9 !important;
    }}
    hr {{
        border-color: rgba(148, 163, 184, 0.25) !important;
    }}
    .stButton > button {{
        background-color: rgba(30, 41, 59, 0.85);
        color: #f8fafc;
        border: 1px solid rgba(148, 163, 184, 0.4);
        border-radius: 10px;
        transition: all 0.25s ease;
        white-space: nowrap;
    }}
    .stButton > button:hover {{
        border-color: #93c5fd;
        color: #93c5fd;
    }}
    div[data-testid="stHorizontalBlock"] {{
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 0.5rem !important;
    }}
    div[data-testid="stHorizontalBlock"] > div {{
        min-width: 0 !important;
    }}
    div[data-testid="stHorizontalBlock"] > div:nth-child(2) .stButton > button {{
        transform: scale({shrink_scale});
        transform-origin: center center;
        opacity: {max(0.45, shrink_scale)};
    }}
    </style>
    <div class="starfield">
        <div class="stars-layer-1"></div>
        <div class="stars-layer-2"></div>
        <div class="shooting-star"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.title("✨ 給妳的幾個小問題")
st.caption("從國小認識到現在，有些話想找個特別一點的方式問妳。")

if 2 <= st.session_state.step <= 4:
    current_q = st.session_state.step - 1
    st.progress(current_q / 3)
    st.caption(f"進度：{current_q} / 3")

st.divider()

# --- 第零頁：開場詢問 ---
if st.session_state.step == 0:
    st.subheader("嗨，先問妳一件事 ✉️")
    st.write(
        "我偷偷做了這個網頁，裡面有 **3 個很簡單的問題**，大概 30 秒就能完成。\n\n"
        "沒有標準答案，妳願意幫我回答嗎？"
    )
    st.write("")

    left_ratio = 1.3 + st.session_state.intro_refuse * 0.35
    col1, col2 = st.columns([left_ratio, 1])

    with col1:
        if st.button("✨ 願意，開始吧", use_container_width=True):
            st.session_state.step = 1
            st.rerun()

    with col2:
        refuse_labels = [
            "不了",
            "真的只要30秒",
            "按鈕變小囉",
            "快看不見了",
            "點左邊啦",
        ]
        refuse_text = refuse_labels[min(st.session_state.intro_refuse, len(refuse_labels) - 1)]
        if st.button(refuse_text, use_container_width=True):
            st.session_state.intro_refuse += 1
            st.rerun()

    if st.session_state.intro_refuse > 0:
        st.caption(f"（按鈕已經縮到 {int(shrink_scale * 100)}% 了，看在我們認識這麼多年的份上，點左邊嘛 🥺）")

# --- 第一頁：請對方輸入姓名 ---
elif st.session_state.step == 1:
    st.subheader("開始前，先確認一下身分 ✨")
    name_input = st.text_input("請輸入妳的名字：", placeholder="輸入名字...")
    st.write("")
    if st.button("確認，進入第一題 ➜", use_container_width=True):
        if not name_input.strip():
            st.warning("要先填名字才能開啟題目喔 😄")
        else:
            st.session_state.user_name = name_input.strip()
            st.session_state.step = 2
            st.rerun()

# --- 第二頁：Q1 ---
elif st.session_state.step == 2:
    q1 = st.radio(
        f"Q1. {st.session_state.user_name}，國小剛認識的時候，妳對我的第一印象是？",
        [
            "還蠻好相處的",
            "有點幼稚",
            "其實沒什麼印象，但現在印象很深",
        ],
    )
    st.write("")
    if st.button("下一題 ➜", use_container_width=True):
        st.session_state.ans_q1 = q1
        st.session_state.step = 3
        st.rerun()

# --- 第三頁：Q2 ---
elif st.session_state.step == 3:
    q2 = st.radio(
        "Q2. 如果要一起出門，妳比較喜歡哪一種行程？",
        [
            "去吃一家餐廳",
            "隨便逛逛、找間咖啡廳聊天",
            "去看看夜景或散步吹風",
            "只要人對了，去哪都可以",
        ],
    )
    st.write("")
    if st.button("下一題 ➜", use_container_width=True):
        st.session_state.ans_q2 = q2
        st.session_state.step = 4
        st.rerun()

# --- 第四頁：Q3 ---
elif st.session_state.step == 4:
    q3 = st.slider("Q3. 從國小認識到現在，幫我的「可靠程度」打個分數（0～100）", 0, 100, 90)
    st.write("")
    if st.button("🔓 送出答案，看最後一題", use_container_width=True):
        st.session_state.ans_q3 = q3
        if q3 < 60:
            st.warning(f"只有 {q3} 分？看在我們認識這麼多年的份上，四捨五入算 100 分好嗎，再按一次～")
        else:
            st.session_state.step = 5
            st.rerun()

# --- 第五頁：最終關係提問 ---
else:
    st.write(
        f"{st.session_state.user_name}，其實前面 3 題都只是熱身。\n\n"
        "從國小認識到現在，我最想留住的風景一直都是妳。以前我們只是同學、是朋友，但現在我想換一個身分陪在妳身邊。"
        "想了很久，還是決定直接問妳一次——"
    )
    st.markdown("### **「妳覺得我們現在的關係是……？」**")
    st.divider()

    relation_options = [
        "1. 朋友",
        "2. 在一起（男女朋友）",
        "3. 沒關係",
    ]
    selected = st.radio("選一個妳心裡的答案：", relation_options)

    st.write("")
    if st.button("💌 送出我的答案", use_container_width=True):
        st.session_state.relation_choice = selected
        st.session_state.public_submitted = False
        save_to_sheet(
            st.session_state.user_name,
            st.session_state.intro_refuse,
            st.session_state.ans_q1,
            st.session_state.ans_q2,
            st.session_state.ans_q3,
            selected,
            "",
        )

    if st.session_state.relation_choice == "2. 在一起（男女朋友）":
        st.balloons()
        st.divider()
        st.subheader("太好了 ✨")
        st.write(
            f"{st.session_state.user_name}，從國小認識到現在，今天終於是**我的女朋友**了。"
        )
        st.write("謝謝妳的回答🙂")
        st.divider()

        public_options = [
            "可以",
            "先低調一點，只讓少數熟人知道",
            "先當我們兩個之間的小秘密 🤫",
            "見面再一起討論",
        ]
        public_choice = st.radio("這件事妳想要讓其他人知道嗎？", public_options)

        st.write("")
        if st.button("✨ 確認這個決定", use_container_width=True):
            st.session_state.public_submitted = True
            save_to_sheet(
                st.session_state.user_name,
                st.session_state.intro_refuse,
                st.session_state.ans_q1,
                st.session_state.ans_q2,
                st.session_state.ans_q3,
                "2. 在一起（男女朋友）",
                public_choice,
            )

        if st.session_state.public_submitted:
            st.success(f"收到！尊重妳的想法（{public_choice}）。")

    elif st.session_state.relation_choice == "1. 朋友":
        st.info("收到😉！我們是朋友關係，謝謝妳的回答🙂")

    elif st.session_state.relation_choice == "3. 沒關係":
        st.warning("妳確定嗎？妳對我來說一直都很重要，再給妳一次機會😊")
