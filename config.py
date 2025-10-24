# This file is deprecated. Use config/settings.py instead.
# Keeping for backward compatibility only.
from config.settings import settings

# Legacy exports for backward compatibility
ENDPOINT = settings.openai_base_url
API_KEY = settings.openai_api_key
EMBEDDING_MODEL = settings.embedding_model
CHAT_MODEL = settings.chat_model
PG_DSN = settings.database_url


DATA_TEST = [
    {
        "question": "Quy định về học phí của trường như thế nào?",
        "expected_answer": "Học phí được quy định theo từng ngành và năm học, sinh viên cần thanh toán đầy đủ theo quy định.",
        "expected_topics": ["học phí", "quy định", "thanh toán"],
    },
    {
        "question": "Điều kiện để được xét học bổng khuyến học là gì?",
        "expected_answer": "Sinh viên cần có kết quả học tập tốt, không có kỷ luật, và đáp ứng các tiêu chí về hoàn cảnh.",
        "expected_topics": ["học bổng", "điều kiện", "xét duyệt"],
    },
    {
        "question": "Thủ tục đăng ký học phần như thế nào?",
        "expected_answer": "Sinh viên đăng ký qua hệ thống online trong thời gian quy định, cần đảm bảo đủ điều kiện tiên quyết.",
        "expected_topics": ["đăng ký", "học phần", "thủ tục"],
    },
    {
        "question": "Quy định về thi lại và học lại ra sao?",
        "expected_answer": "Sinh viên được thi lại tối đa 2 lần, nếu vẫn không đạt thì phải học lại toàn bộ môn học.",
        "expected_topics": ["thi lại", "học lại", "quy định"],
    },
    {
        "question": "Điều kiện tốt nghiệp của sinh viên?",
        "expected_answer": "Hoàn thành đủ tín chỉ, GPA >= 2.0, không nợ học phí, và bảo vệ thành công đồ án/khóa luận.",
        "expected_topics": ["tốt nghiệp", "điều kiện", "sinh viên"],
    },
    {
        "question": "Quy trình xin thôi học tạm thời?",
        "expected_answer": "Nộp đơn xin phép, có xác nhận của phụ huynh, được phê duyệt bởi khoa và phòng đào tạo.",
        "expected_topics": ["thôi học", "tạm thời", "quy trình"],
    },
    {
        "question": "Chính sách hỗ trợ sinh viên khó khăn?",
        "expected_answer": "Trường có các chương trình hỗ trợ học phí, học bổng xã hội, và việc làm thêm cho sinh viên.",
        "expected_topics": ["hỗ trợ", "khó khăn", "chính sách"],
    },
]
