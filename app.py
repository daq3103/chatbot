import streamlit as st
import time, uuid
from rag.service import answer_rag
from analytics.session_tracker import session_tracker
from analytics.session_dashboard import show_session_dashboard
from evaluation.dashboard import show_evaluation_dashboard

st.title("RAG Chatbot")

# ==== Main App ====
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    session_tracker.start_new_session(st.session_state.session_id)

# ==== Auth state & Sidebar controls ====
user_obj = getattr(st, "user", None)
is_logged_in = bool(getattr(user_obj, "is_logged_in", False))
user_dict = user_obj.to_dict() if (is_logged_in and hasattr(user_obj, "to_dict")) else {}
print( user_dict )
user_name = user_dict.get("name")



with st.sidebar:
    st.subheader("Tài khoản")
    if is_logged_in:
        st.markdown(f"Xin chào, **{user_name}**")
        if st.button("Log out"):
            try:
                st.logout()
                st.session_state.pop("greeted", None)
                st.rerun()
            except Exception as e:
                st.error(f"Lỗi đăng xuất: {e}")
    else:
        st.info("Bạn chưa đăng nhập")
        if st.button("Log in"):
            try:
                st.login()
                st.rerun() 
            except Exception as e:
                st.error(f"Lỗi đăng nhập: {e}")

page = st.sidebar.selectbox("Choose Page", ["Chat", "Phân tích", "Đánh giá hệ thống"])

if page == "Phân tích":
    show_session_dashboard()
    st.stop()

if page == "Đánh giá hệ thống":
    show_evaluation_dashboard()
    st.stop()

if page == "Chat" and not is_logged_in:
    st.warning("Vui lòng đăng nhập để sử dụng Chat.")
    st.stop()

# One-time greeting on first login
if is_logged_in and not st.session_state.get("greeted"):
    greeting = f"Xin chào {user_name}! Mình có thể hỗ trợ gì cho bạn hôm nay?"
    st.session_state.messages.append({"role": "assistant", "content": greeting})
    st.session_state["greeted"] = True

for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    else:
        st.chat_message("assistant").markdown(msg["content"])

if prompt := st.chat_input("Nhập câu hỏi của bạn:"):
    user_msg = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_msg)
    session_tracker.track_message("user", prompt)

    start_time = time.time()
    with st.spinner("Đang trả lời..."):
        answer = answer_rag(prompt)
    response_time = int((time.time() - start_time) * 1000)

    st.session_state.messages.append({"role": "assistant", "content": answer})
    session_tracker.track_message("assistant", answer, response_time_ms=response_time)
    session_tracker.track_question(prompt, response_time)
    st.rerun()
