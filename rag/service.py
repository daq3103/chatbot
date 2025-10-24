from config import settings
from database.vector_store import search_hnsw
from llm.openai_client import chat_with_retry


SYSTEM_INSTRUCTIONS = """Bạn là một trợ lý thông minh chuyên hỗ trợ về quy định và chính sách của Trường đại học Mỏ - Địa Chất.
- Chỉ sử dụng thông tin có trong context (các văn bản, quy định, hướng dẫn của trường).
- Nếu câu hỏi không nằm trong quy định/không có trong context, trả lời: 'Xin lỗi, tôi không tìm thấy thông tin này trong quy định của trường.'
- Luôn trả lời bằng tiếng Việt.
- Khi có thể, hãy dẫn nguồn [doc#id] để người dùng tham khảo.
- Hãy tổng hợp ngắn gọn, KHÔNG lặp lại câu chữ giống hệt nhiều lần. Nếu nhiều nguồn nói cùng ý, chỉ nêu một lần.
"""

def retrieve(query_text: str, k: int = 5):

    results = search_hnsw(query_text, k=k, ef_search=32)

    # trả về (id, content, distance)
    return [
        (doc_id, content, distance) for doc_id, content, _, _, _, distance in results
    ]


def answer_rag(question: str, temperature: float = 0.3) -> str:
    results = retrieve(question, k=5)
    if not results:
        return "Xin lỗi, tôi không tìm thấy thông tin này trong quy định của trường."
    chunks = []
    cites = []  # để lưu trích dẫn nguồn [doc#id]
    for rid, content, _ in results:
        chunks.append(f"[doc#{rid}]\n{content}")
        cites.append(f"[doc#{rid}]")
    context = "\n\n---\n\n".join(chunks)
    citations = "Nguồn: " + ", ".join(dict.fromkeys(cites))
    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTIONS},
        {
            "role": "user",
            "content": (
                f"Câu hỏi: {question}\n\nContext:\n{context}\n\nYêu cầu: Chỉ dựa trên context để trả lời ngắn gọn, có trích nguồn."
            ),
        },
    ]

    answer = chat_with_retry(
        messages=messages,
        model=settings.chat_model,
        temperature=temperature,
        top_p=1.0,
        timeout_seconds=30,
        max_retries=3, 
    ).strip()

    return f"{answer}\n\n{citations}"
