import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import os
from datetime import datetime, timedelta

st.set_page_config(page_title="公式スケジュールメーカー Direct UI", layout="centered")

# --- 💡 便利機能：時間の自動変換 ---
def format_time(t_str):
    t_str = t_str.replace(":", "").strip()
    if len(t_str) == 4 and t_str.isdigit():
        hour = int(t_str[:2])
        minute = t_str[2:]
        return f"{hour}:{minute}"
    return t_str

# --- 📝 1. 入力セクション（上部に配置） ---
st.header("📝 スケジュールの入力")

# 期間設定
st.subheader("📅 配信期間設定")
today = datetime.now()
start_of_week = today - timedelta(days=today.weekday())
date_range = st.date_input(
    "期間を選択", 
    value=(start_of_week, start_of_week + timedelta(days=6)), 
    format="YYYY/MM/DD"
)
period_str = f"{date_range[0].strftime('%m/%d')} - {date_range[1].strftime('%m/%d')}" if len(date_range) == 2 else ""

# 曜日ごとの予定入力（平置き）
st.subheader("🎮 曜日ごとの予定")
days_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
all_schedules = {}

for day in days_labels:
    num_slots = st.number_input(f"【{day}】の配信枠数 (0でお休み)", 0, 3, 1, key=f"num_{day}")
    
    if num_slots > 0:
        with st.container(border=True):
            st.markdown(f"##### 🔵 {day} (配信予定あり)")
            slots = []
            for i in range(num_slots):
                c1, c2, c3 = st.columns([1, 1.8, 0.7])
                with c1: t_raw = st.text_input("時間", "", key=f"{day}_t_{i}", placeholder="2100等")
                with c2: c = st.text_input("内容", "", key=f"{day}_c_{i}", placeholder="タイトル")
                with c3: color_choice = st.selectbox("色", ["通常", "赤", "青"], key=f"{day}_col_{i}")
                slots.append({"time": format_time(t_raw), "content": c, "color": color_choice})
            all_schedules[day] = slots
    else:
        st.markdown(f"**⚪ {day} (お休み)**")
        st.divider()
        all_schedules[day] = []

st.markdown("---")

# --- 🚀 2. 生成ボタン（中央に大きく配置） ---
# use_container_width=True で横幅いっぱいの大きなボタンになります
generate_btn = st.button("✨ この内容でヘッダー画像を生成する", type="primary", use_container_width=True)

st.markdown("---")

# --- 🖼️ 3. プレビューセクション（下部に配置） ---
if generate_btn:
    st.header("🖼️ 完成プレビュー")
    base_path = "base_image.png"
    if not os.path.exists(base_path):
        st.error("背景画像 'base_image.png' が見つかりません！")
    else:
        img = Image.open(base_path).convert("RGB").resize((1500, 500))
        draw = ImageDraw.Draw(img)

        def load_bold_font(size):
            paths = ["C:/Windows/Fonts/meiryob.ttc", "C:/Windows/Fonts/msjhbd.ttc", "C:/Windows/Fonts/yu-gothic-bold.ttc"]
            for p in paths:
                if os.path.exists(p): return ImageFont.truetype(p, size)
            return ImageFont.load_default()

        # 📍 設定：ご指定の座標を完璧に維持
        COLORS = {"通常": (100, 90, 85), "赤": (180, 60, 100), "青": (60, 100, 180)}
        coords_x = {"left": (560, 680), "right": (1080, 1200)}
        coords_y = {"Mon": 120, "Tue": 228, "Wed": 336, "Thu": 444, "Fri": 113, "Sat": 245, "Sun": 415}

        f = load_bold_font(34)

        for day, streams in all_schedules.items():
            col_key = "left" if day in ["Mon", "Tue", "Wed", "Thu"] else "right"
            x_time, x_content = coords_x[col_key]
            y_base = coords_y[day]
            
            valid_streams = [s for s in streams if s["content"].strip() != ""]
            
            if not valid_streams:
                continue
            
            count = len(valid_streams)
            if count == 1: positions = [y_base]
            elif count == 2: positions = [y_base - 25, y_base + 10]
            else: positions = [y_base - 42, y_base, y_base + 42]

            for i, s in enumerate(valid_streams):
                y_pos = positions[i]
                current_color = COLORS.get(s["color"], COLORS["通常"])
                # anchor="ls" でドット線の上に正確に着地
                draw.text((x_time, y_pos), s["time"], font=f, fill=current_color, anchor="ls")
                draw.text((x_content, y_pos), s["content"], font=f, fill=current_color, anchor="ls")

        # 期間表示 (ロゴ下)
        draw.text((80, 170), period_str, font=load_bold_font(28), fill=(110, 130, 160))

        # プレビュー表示
        st.image(img, use_container_width=True)
        
        # 保存ボタンも大きく配置
        img.save("official_header.png")
        with open("official_header.png", "rb") as f_save:
            st.download_button("📥 完成画像を保存する", f_save, "official_schedule.png", use_container_width=True)
else:
    st.info("上の入力欄を埋めて、青色の生成ボタンを押してください！")