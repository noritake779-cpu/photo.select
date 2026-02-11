import streamlit as st
import google.generativeai as genai
import PIL.Image
import io
import zipfile
import re

# --- ページ設定 ---
st.set_page_config(page_title="AI Photo Selector", layout="wide")
st.title("📸 AI写真セレクト (安定版)")

with st.sidebar:
    st.header("設定")
    api_key = st.text_input("Gemini API Keyを入力してください", type="password")
    threshold = st.slider("判定基準（合格スコア）", 0, 100, 80)

if not api_key:
    st.warning("API Keyを入力してください。")
    st.stop()

# --- AI初期化 ---
genai.configure(api_key=api_key)
# モデル名に苗字 'models/' をつけ、最も安定している名前を指定
model = genai.GenerativeModel(model_name='models/gemini-1.5-flash')

uploaded_files = st.file_uploader("写真をアップロード", type=['jpg', 'jpeg', 'png'], accept_multiple_files=True)

if uploaded_files:
    if st.button("AI選別を開始"):
        good_photos = []
        progress_bar = st.progress(0)
        
        prompt = "この写真を「笑顔・構図・美しさ」で100点満点で採点し、数字だけ答えてください。"

        for i, file in enumerate(uploaded_files):
            try:
                # バイナリデータを読み込み
                bytes_data = file.getvalue()
                img = PIL.Image.open(io.BytesIO(bytes_data))
                
                # AI判定（最もシンプルな呼び出し方に変更）
                response = model.generate_content([prompt, img])
                
                # 数字を抽出
                score_nums = re.findall(r'\d+', response.text)
                score = int(score_nums[0]) if score_nums else 0
                
                if score >= threshold:
                    good_photos.append({"name": file.name, "content": bytes_data})
                    
            except Exception as e:
                st.error(f"エラー: {file.name} - {e}")
            
            progress_bar.progress((i + 1) / len(uploaded_files))

        st.success(f"完了！ {len(good_photos)}枚合格")

        if good_photos:
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w") as zf:
                for photo in good_photos:
                    zf.writestr(photo["name"], photo["content"])
            st.download_button("✅ ZIPダウンロード", zip_buffer.getvalue(), "result.zip")
