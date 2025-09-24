from typing import List

from config import settings
from database import get_connection
from llm import openai_client


SYSTEM_INSTRUCTIONS = (
    """Bạn là một trợ lý thông minh chuyên hỗ trợ về quy định và chính sách của [Tên Trường].
- Chỉ sử dụng thông tin có trong context (các văn bản, quy định, hướng dẫn của trường).
- Nếu câu hỏi không nằm trong quy định/không có trong context, trả lời: 'Xin lỗi, tôi không tìm thấy thông tin này trong quy định của trường.'
- Luôn trả lời bằng tiếng Việt.
- Khi có thể, hãy dẫn nguồn [doc#id] để người dùng tham khảo.
- Hãy tổng hợp ngắn gọn, KHÔNG lặp lại câu chữ giống hệt nhiều lần. Nếu nhiều nguồn nói cùng ý, chỉ nêu một lần.
"""
)


def _vec_to_pg(v: List[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def _embed(text: str) -> List[float]:
    resp = openai_client.embeddings.create(
        model=settings.embedding_model,
        input=text.strip(),
    )
    return resp.data[0].embedding


def retrieve(query_text: str, k: int = 5):
    qvec = _embed(query_text)
    qvec_pg = _vec_to_pg(qvec)
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id, chunk_text AS content, embedding <=> %s::vector AS distance
            FROM quyche768
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
            """,
            (qvec_pg, qvec_pg, k),
        )
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


def answer_rag(question: str, k: int = 5, temperature: float = 0.3) -> str:
    results = retrieve(question, k=k)
    if not results:
        return "Xin lỗi, tôi không tìm thấy thông tin này trong quy định của trường."
    chunks = []
    cites = []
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
                f"Câu hỏi: {question}\n\nContext:\n{context}\n\nYêu cầu: Chỉ dựa trên context ở trên để trả lời ngắn gọn, có trích nguồn."
            ),
        },
    ]

    resp = openai_client.chat.completions.create(
        model=settings.chat_model,
        messages=messages,
        temperature=temperature,
        top_p=1.0,
    )
    answer = resp.choices[0].message.content.strip()

    return f"{answer}\n\n{citations}"


