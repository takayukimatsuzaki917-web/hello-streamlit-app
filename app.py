# Streamlitというライブラリを読み込む
import streamlit as st

# アプリの基本設定（タイトル・アイコン・レイアウト）
st.set_page_config(
    page_title="Hello World 多言語アプリ",  # ブラウザのタブに表示される名前
    page_icon="🌍",                        # タブのアイコン
    layout="centered"                     # 画面中央に配置
)

# 各言語ごとの表示メッセージを辞書（dict）で定義
MESSAGES = {
    "日本語": "こんにちは",
    "English": "Hello World",
    "Français": "Bonjour le monde",
    "Deutsch": "Hallo Welt"
}

# アプリのタイトルを表示
st.title("🌍 Hello World 多言語アプリ")

# 区切り線を表示（見た目を整えるため）
st.markdown("---")

# ラジオボタン（選択肢）を表示
selected_language = st.radio(
    "言語を選択してください",           # 上に表示される説明文
    options=list(MESSAGES.keys()),    # 選択肢（辞書のキーをリストに変換）
    horizontal=True                  # 横並びにする
)

# 見出しを表示
st.markdown("## 結果")

# 選択された言語に対応するメッセージを表示
# 例：selected_language = "日本語" → "こんにちは" が表示される
st.info(MESSAGES[selected_language])