import os
from dotenv import load_dotenv

load_dotenv()

ENDPOINT = os.getenv("endpoint", "https://models.github.ai/inference")
API_KEY = os.getenv("api_key")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small")
CHAT_MODEL = os.getenv("CHAT_MODEL", "openai/gpt-4o-mini")

PG_DSN = "postgresql://postgres:admin@localhost:5433/test"


SYSTEM_INSTRUCTIONS = """Bạn là một trợ lý thông minh chuyên hỗ trợ về quy định và chính sách của [Tên Trường].
- Chỉ sử dụng thông tin có trong context (các văn bản, quy định, hướng dẫn của trường).
- Nếu câu hỏi không nằm trong quy định/không có trong context, trả lời: 'Xin lỗi, tôi không tìm thấy thông tin này trong quy định của trường.'
- Luôn trả lời bằng tiếng Việt.
- Khi có thể, hãy dẫn nguồn [doc#id] để người dùng tham khảo.
- Hãy tổng hợp ngắn gọn, KHÔNG lặp lại câu chữ giống hệt nhiều lần. Nếu nhiều nguồn nói cùng ý, chỉ nêu một lần.
"""
