import streamlit as st
from rag.service import answer_rag
from PIL import Image
import io

st.title("RAG Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Hàm xử lý ảnh (OCR hoặc vision)
def process_uploaded_image(image_file):
    """Xử lý ảnh để trích xuất text hoặc phân tích"""
    try:
        # Chuyển UploadedFile thành PIL Image
        image = Image.open(image_file)
        
        # Ở đây bạn có thể thêm:
        # - OCR với Tesseract
        # - Gọi API vision
        # - Xử lý ảnh khác
        return ""
        
    except Exception as e:
        return f"Lỗi xử lý ảnh: {str(e)}"

# Hiển thị lịch sử hội thoại
for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
            # Hiển thị ảnh nếu có trong tin nhắn
            if "image" in msg:
                st.image(msg["image"], width=300)
    else:
        st.chat_message("assistant").markdown(msg["content"])

# Sidebar cho upload ảnh
with st.sidebar:
    st.header("📎 Upload ảnh")
    uploaded_image = st.file_uploader(
        "Chọn ảnh để gửi kèm câu hỏi:",
        type=['png', 'jpg', 'jpeg', 'gif'],
        help="Ảnh sẽ được gửi kèm với câu hỏi tiếp theo"
    )
    
    if uploaded_image:
        st.image(uploaded_image, caption="Ảnh đã chọn", width=200)
        if st.button("❌ Xóa ảnh"):
            uploaded_image = None
            st.rerun()

# Debug: Hiển thị ảnh từ session state (để test)
if st.sidebar.button("🔍 Debug: Lấy ảnh từ tin nhắn cuối"):
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "user" and "image" in msg:
            st.sidebar.write(f"Tìm thấy ảnh: {msg['image'].name}")
            
            # Xử lý ảnh từ session state
            analysis = process_uploaded_image(msg["image"])
            st.sidebar.write("Phân tích:", analysis)
            
            # Hiển thị ảnh
            st.sidebar.image(msg["image"], width=150)
            break

if prompt := st.chat_input("Nhập câu hỏi của bạn:"):
    # Tạo message cho user
    user_msg = {"role": "user", "content": prompt}
    if uploaded_image:
        user_msg["image"] = uploaded_image
        user_msg["content"] += f" [Kèm ảnh: {uploaded_image.name}]"
    
    st.session_state.messages.append(user_msg)
    
    with st.spinner("Đang trả lời..."):
        if uploaded_image:
            # Xử lý ảnh thực tế
            image_analysis = process_uploaded_image(uploaded_image)
            answer = answer_rag(prompt) + f"\n\n🔍 **Phân tích ảnh:**\n{image_analysis}"
        else:
            # Kiểm tra xem có tin nhắn nào có ảnh không
            last_image = None
            for msg in reversed(st.session_state.messages[:-1]):  # Bỏ tin nhắn vừa thêm
                if msg["role"] == "user" and "image" in msg:
                    last_image = msg["image"]
                    break
            
            if last_image and ("ảnh" in prompt.lower() or "hình" in prompt.lower()):
                image_analysis = process_uploaded_image(last_image)
                answer = f"Tôi đã phân tích ảnh {last_image.name}:\n\n{image_analysis}\n\n" + answer_rag(prompt)
            else:
                answer = answer_rag(prompt)
    
    st.session_state.messages.append({"role": "assistant", "content": answer})
    print(st.session_state.messages)
    st.rerun()

#1450