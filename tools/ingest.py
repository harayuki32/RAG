# ★追加：必要なインポート
import argparse
from pathlib import Path
from dotenv import load_dotenv
from database.loader import get_webpage_text
from database.chunker import split_into_chunks
from database.embedding import create_embedding_model
from database.vector_store import create_vector_store, load_vector_store



# ★追加：URLからベクトルDBを作成する
def ingest_url(url, embedding_model, db_name, db_path):

    # ① Webページを取得
    docs = get_webpage_text(url)

    # ② チャンク分割
    chunks = split_into_chunks(docs)

    # ③ Embeddingモデルを生成
    embeddings = create_embedding_model(embedding_model)
    

    # ④ ベクトル化してDBに保存
    vector_store = create_vector_store(
        chunks=chunks,
        embedding_model=embeddings,
        db_name=db_name,
        db_path=db_path
    )

    return vector_store


# ★追加：run.shのメニュー1から実行
if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--url", type=str, required=True)
    args = parser.parse_args()

    # APIキーを読み込む
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(env_path)

    embedding_model = "gemini-embedding-001"
    db_name = "rag_documents_cosine"
    db_path = str(
        Path(__file__).resolve().parent.parent
        / "database" / "chroma_db"
    )

    # 登録状況を確認する
    embeddings = create_embedding_model(embedding_model)

    vector_store = load_vector_store(
        embedding_model=embeddings,
        db_name=db_name,
        db_path=db_path
    )

    existing_data = vector_store.get(
        where={"source": args.url},
        limit=1,
        include=[]
    )

    if existing_data["ids"]:
        print("登録済みURLのため、DB作成を省略します")
    else:
        ingest_url(
            url=args.url,
            embedding_model=embedding_model,
            db_name=db_name,
            db_path=db_path
        )
        print("URLをデータベースに保存しました")