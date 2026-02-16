import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin

st.title("🕵️‍♀️ 行政情報ハンター（診断モード付）")

# --- サイドバー設定 ---
with st.sidebar:
    st.header("検索設定")
    target_url = st.text_input(
        "URL", 
        "https://www.moj.go.jp/MINJI/index.html" # 民事局
    )
    keyword = st.text_input("キーワード", "登記")
    search_btn = st.button("検索開始")

# --- メイン処理 ---
if search_btn:
    st.write(f"アクセス先: {target_url}")
    
    # 対策1：普通のブラウザのふりをする（名札をつける）
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
    }

    try:
        # サイトにアクセス
        response = requests.get(target_url, headers=headers, timeout=10)
        
        # 対策2：文字コードを強制的にUTF-8にする（法務省はUTF-8）
        response.encoding = "utf-8"
        
        # ステータスコードの確認（200なら成功、403なら拒否）
        if response.status_code == 200:
            st.success(f"✅ サイトへの接続に成功しました (Status: 200)")
        else:
            st.error(f"❌ サイトに接続できませんでした (Status: {response.status_code})")
            st.stop() # 処理を中断

        soup = BeautifulSoup(response.text, "html.parser")
        
        # 診断：ページのタイトルを表示（文字化けしていないか確認）
        page_title = soup.title.text.strip() if soup.title else "タイトルなし"
        st.info(f"ページタイトル: {page_title}")
        
        # リンクを探す
        all_links = soup.find_all("a")
        st.write(f"📄 ページ内のリンク総数: {len(all_links)} 個")
        
        results = []
        
        for link in all_links:
            # テキストを取得（画像リンクの場合は alt 属性も探す）
            text = link.text.strip()
            img = link.find("img")
            if not text and img and img.get("alt"):
                text = img.get("alt") # 画像の説明文を使う

            href = link.get("href")
            
            if not text or not href:
                continue

            # キーワード判定
            if keyword in text:
                full_url = urljoin(target_url, href)
                results.append([text, full_url])
        
        # --- 結果表示 ---
        if len(results) > 0:
            st.success(f"🎉 「{keyword}」を含むリンクが {len(results)} 件見つかりました！")
            df = pd.DataFrame(results, columns=["タイトル", "URL"])
            st.dataframe(
                df,
                column_config={"URL": st.column_config.LinkColumn("リンク")}
            )
        else:
            st.warning(f"リンクは読み込めましたが、「{keyword}」は見つかりませんでした。")
            st.write("▼ 読み取れているリンクの一部（デバッグ用）:")
            # どんなリンクが見えているか最初の5個だけ表示してみる
            for i, link in enumerate(all_links[:5]):
                st.text(f"{i+1}: {link.text.strip()}")

    except Exception as e:
        st.error(f"エラーが発生しました: {e}")