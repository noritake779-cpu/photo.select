import streamlit as st
import google.generativeai as genai
import PIL.Image
import io
import zipfile
import re

# --- ページ設定 ---
st.set_page_config(page_title="AI Photo Selector", layout="wide")
st.title("📸 AI写真セレクト & 一括出力")

# --- サイドバー設定 ---
with st.sidebar:
    st.header("設定")
    api_key = st.text_input("Gemini API Keyを入力してください", type="password")
    threshold = st.slider("判定基準（合格スコア）", 0, 100, 80)

if not api_key:
    st.warning("左側のサイドバーに Gemini API Key を入力してください。")
    st.stop()

# --- AIモデルの初期化 ---
try:
    genai.configure(api_key=api_key)
    # エラー回避のため、モデル名をシンプルに指定
    model = genai.GenerativeModel('gemini-1.5-flash') 
except Exception as e:
    st.error(f"初期化エラー: {e}")
    st.stop()

# --- ファイルアップロード ---
uploaded_files = st.file_uploader(
    "写真をアップロードしてください", 
    type=['jpg', 'jpeg', 'png'], 
    accept_multiple_files=True
)

if uploaded_files:
    if st.button("AIで選別を開始する"):
        good_photos = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        prompt = "この写真を「笑顔・構図・美しさ」で100点満点で採点し、数字だけ答えてください。"

        for i, file in enumerate(uploaded_files):
            status_text.text(f"解析中: {file.name}")
            try:
                img = PIL.Image.open(file)
                # 安全に呼び出すための処理
                response = model.generate_content(img)
                # 採点用のプロンプトを別途送るか、画像と一緒に送る
                response = model.generate_content([prompt, img])
                
                score_match = re.search(r'\d+', response.text)
                score = int(score_match.group()) if score_match else 0
                
                if score >= threshold:
                    good_photos.append({"name": file.name, "content": file.getvalue(), "score": score})
            except Exception as e:
                st.error(f"エラー: {file.name} - {e}")
            
            progress_bar.progress((i + 1) / len(uploaded_files))

        st.success(f"完了！ {len(good_photos)}枚合格")

        if good_photos:
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w") as zf:
                for photo in good_photos:
                    zf.writestr(photo["name"], photo["content"])
            
            st.download_button("✅ ZIPダウンロード", zip_buffer.getvalue(), "photos.zip", "application/zip")