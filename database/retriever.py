import numpy as np

# def cosine_similarity(vec1, vec2):
#     """コサイン類似度を計算する関数"""
#     dot_product = np.dot(vec1, vec2)
#     norm1 = np.linalg.norm(vec1)
#     norm2 = np.linalg.norm(vec2)
#     return dot_product / (norm1 * norm2)

# def find_relevant_chunks(question, chunk_embeddings,client,embedding_model,top_k=2):
#     """質問に関連するチャンクを見つける関数"""
#     # 質問をベクトル化
#     question_embedding = embed_text(client,question,embedding_model)

#     # 各チャンクとの類似度を計算
#     similarities = []
#     for i, chunk_data in enumerate(chunk_embeddings):
#         similarity = cosine_similarity(question_embedding, chunk_data["embedding"])
#         similarities.append({
#             "index": i,
#             "similarity": similarity,
#             "text": chunk_data["text"]
#         })

#     # 類似度の高い順にソート
#     similarities.sort(key=lambda x: x["similarity"], reverse=True)

#     # 上位k個を返す
#     return similarities[:top_k]



# ★追加：Chromaを使った類似度検索
def find_relevant_chunks(question, vector_store, k=3):
    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    return results

# ★修正：Retrieverオブジェクトを返す
def create_retriever(vector_store, k=3):
    return vector_store.as_retriever(
        search_kwargs={"k": k}
    )