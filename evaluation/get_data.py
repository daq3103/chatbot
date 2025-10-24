from rag.service import retrieve, answer_rag


sample_queries = [
    "Khối lượng tín chỉ tối thiểu mỗi học kỳ là bao nhiêu và có ngoại lệ nào?",
    "Có mấy đợt đăng ký học phần trong một học kỳ và mốc thời gian từng đợt?",
    "Khi nào sinh viên được rút bớt học phần đã đăng ký và hậu quả nếu quá hạn?",
    "Điều kiện để học cùng lúc hai chương trình là gì (yêu cầu điểm và số tín chỉ đăng ký)?",
    "Các mức cảnh báo học tập dẫn đến giới hạn đăng ký tín chỉ như thế nào?",
    "Cách tính điểm học phần đối với học và thi trực tiếp so với trực tuyến ra sao?",
    "Sinh viên cần đáp ứng những điều kiện nào để được xét và công nhận tốt nghiệp?",
]

expected_responses = [
    "Tối thiểu 14 tín chỉ cho sinh viên học lực bình thường, 10 tín chỉ cho sinh viên đang bị xếp hạng học lực yếu; không quy định tối thiểu ở học kỳ phụ.",
    "Có 3 đợt: Đợt 1 trước khi bắt đầu học kỳ ít nhất 4 tuần; Đợt 2 kết thúc muộn nhất 2 tuần trước khi bắt đầu học kỳ; Đợt 3 (đăng ký bổ sung) kết thúc muộn nhất 1 tuần trước khi bắt đầu học kỳ; học kỳ phụ không có Đợt 3.",
    "Sau 2 tuần kể từ đầu học kỳ chính hoặc sau 1 tuần kể từ đầu học kỳ phụ; quá thời hạn, nếu không đi học thì bị xem là tự ý bỏ học và nhận điểm F cho học phần đó.",
    "Ngành chính của chương trình 2 phải khác chương trình 1; đã học tối thiểu 1 học kỳ; TBC tích lũy ≥ 2,0 và TBC học kỳ ≥ 2,0; sau khi được phép, mỗi học kỳ phải đăng ký ít nhất 3 tín chỉ của chương trình 2.",
    "Đang cảnh báo mức 1: được đăng ký tối đa 18 tín chỉ và tối thiểu 10; cảnh báo mức 2: tối đa 14 tín chỉ và tối thiểu 10; mức cảnh báo tăng dựa trên tỷ lệ tín chỉ không đạt hoặc điểm trung bình học kỳ rất thấp.",
    "Học và thi trực tiếp: điểm học phần = 0,6*A + 0,3*B + 0,1*C; học và thi trực tuyến: 0,5*A + 0,4*B + 0,1*C (A: thi cuối kỳ; B: TB kiểm tra thường xuyên/giữa kỳ/tiểu luận; C: TB thảo luận và chuyên cần).",
    "Không bị truy cứu trách nhiệm hình sự/đình chỉ tại thời điểm xét; tích lũy đủ khối lượng chương trình; TBC tích lũy toàn khóa ≥ 2,0; đáp ứng yêu cầu nhóm học phần/điều kiện do Hiệu trưởng quy định; có QPAN và hoàn thành GDTC; đạt chuẩn đầu ra ngoại ngữ và CNTT.",
]



def get_dataset(queries, expected_responses):
    dataset = []
    for query, expected_response in zip(queries, expected_responses):
        relevant_chunk = retrieve(query)
        response = answer_rag(query, relevant_chunk)
        dataset.append(
            {
                "user_input": query,
                "relevant_chunking": relevant_chunk,
                "response": response,
                "expect_response": expected_response,
            }
        )
    return dataset



# Sử dụng:
dataset = get_dataset(sample_queries, expected_responses)
