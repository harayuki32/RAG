from pathlib import Path
from dotenv import load_dotenv
import argparse

# ★追加：LangChain版の処理
from tools.ingest import ingest_url
from database.embedding import create_embedding_model
from database.vector_store import load_vector_store
from database.retriever import create_retriever
from chat.prompt import create_prompt
from chat.llm import create_llm
#追加
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser


def rag_qa(question,provider):

    # ★追加：APIキーを読み込む
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(env_path)

    # ② 使用モデルを設定
    if provider == "gemini":
        # ★追加：Geminiで使用するモデル
        embedding_model = "gemini-embedding-001"
        llm_model = "gemini-3.1-flash-lite"

    elif provider == "openai":
        
        # ★追加：OpenAIで使用するモデル
        embedding_model = "text-embedding-3-small"
        llm_model = "gpt-4o-mini"
    else:
        raise ValueError(f"未対応のAPIです: {provider}")


    # ③ DBの設定
    # db_name = "rag_documents"

    # ★修正：新しいコレクション名
    db_name = "rag_documents_cosine"

    db_path = str(
        Path(__file__).resolve().parent.parent
        /"database" /"chroma_db"
    )


    # ⑤ Embeddingモデルを生成
    embeddings = create_embedding_model(embedding_model)


    # ⑥ 保存済みDBを読み込む
    vector_store = load_vector_store(
        embedding_model=embeddings,
        db_name=db_name,
        db_path= db_path
    )

    # print("コレクション名:", vector_store._collection.name)
    # print("距離設定:", vector_store._collection.configuration["hnsw"]["space"])

    # data = vector_store.get(
    # limit=1,
    # include=["documents", "metadatas", "embeddings"]
    # )


    # ★修正：各インスタンスを準備
    retriever = create_retriever(vector_store)
    prompt = create_prompt()
    llm = create_llm(llm_model)

    # ★追加：検索したDocumentの本文を結合
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    llm_chain = (
        {
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    # ★修正：質問文だけでRAG全体を実行
    answer = llm_chain.invoke(question)

    return answer


# ★追加：main.pyを直接実行したときだけ動作
if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--question", type=str, required=True)
    parser.add_argument("--provider", type=str, required=True)

    args = parser.parse_args()

    answer = rag_qa(args.question, args.provider)

    print("生成された回答:",answer)