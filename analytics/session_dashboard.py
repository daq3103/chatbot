import streamlit as st
import plotly.express as px
import pandas as pd
from analytics.session_tracker import session_tracker


def show_session_dashboard():
    """Dashboard cho session hiện tại"""
    st.title("📊 Phân tích Session Chatbot")

    # Lấy stats
    stats = session_tracker.get_stats()

    if not stats:
        st.info("🔄 Chưa có session nào đang hoạt động. Hãy bắt đầu chat để xem analytics!")
        return

    # Hiển thị thông tin session
    st.subheader(f"🎯 Session hiện tại: `{stats['session_id']}`")

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("💬 Tổng tin nhắn", stats["total_messages"])

    with col2:
        st.metric("❓ Số câu hỏi", stats["total_questions"])

    with col3:
        st.metric("⏱️ Thời gian hoạt động", f"{stats['duration_seconds']}s")

    with col4:
        st.metric("🚀 Avg Response Time", f"{stats['avg_response_time']}ms")

    # Chia layout thành 2 cột
    col_left, col_right = st.columns([1, 1])

    with col_left:
        # Câu hỏi phổ biến trong session
        st.subheader("📈 Câu hỏi trong session")
        popular_questions = session_tracker.get_popular_questions(limit=5)
        
        if popular_questions:
            df_questions = pd.DataFrame(popular_questions)
            
            # Bar chart cho questions
            fig_questions = px.bar(
                df_questions,
                x="count",
                y="question",
                orientation='h',
                title="Số lần hỏi mỗi câu hỏi",
                labels={"count": "Số lần", "question": "Câu hỏi"}
            )
            fig_questions.update_layout(height=400)
            st.plotly_chart(fig_questions, use_container_width=True)
        else:
            st.info("Chưa có câu hỏi nào trong session này")

    with col_right:
        # Response time distribution
        st.subheader("⚡ Phân bố Response Time")
        messages = session_tracker.current_session["messages"]
        response_times = [
            msg["response_ms"]
            for msg in messages
            if msg["response_ms"] is not None
        ]

        if response_times:
            fig_response = px.histogram(
                x=response_times,
                title="Phân bố thời gian phản hồi (ms)",
                labels={"x": "Response Time (ms)", "y": "Frequency"},
            )
            fig_response.update_layout(height=400)
            st.plotly_chart(fig_response, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu response time")

    # Message timeline
    st.subheader("💬 Timeline tin nhắn")
    recent_messages = session_tracker.get_recent_messages(limit=10)

    if recent_messages:
        # Hiển thị dạng list đơn giản
        for msg in recent_messages:
            icon = "👤" if msg["type"] == "user" else "🤖"
            
            with st.expander(f"{icon} {msg['time']} - {msg['type'].upper()}"):
                st.write(msg["content"])
                if msg["response_ms"]:
                    st.caption(f"Response time: {msg['response_ms']}ms")
    else:
        st.info("Chưa có tin nhắn nào trong session")

    # Questions detail table
    st.subheader("📊 Chi tiết câu hỏi")
    if popular_questions:
        df_questions_detail = pd.DataFrame(popular_questions)
        st.dataframe(
            df_questions_detail,
            column_config={
                "question": "Câu hỏi",
                "count": "Số lần hỏi", 
                "avg_time": "Avg Response Time (ms)"
            },
            hide_index=True,
            use_container_width=True
        )

    # Control buttons
    st.subheader("🎮 Điều khiển Session")
    col_btn1, col_btn2 = st.columns(2)

    with col_btn1:
        if st.button("🔄 Reset Session", type="secondary"):
            session_tracker.clear_session()
            st.rerun()

    with col_btn2:
        if st.button("📥 Export Session Data", type="primary"):
            import json
            
            session_data = session_tracker.current_session
            session_json = json.dumps(session_data, ensure_ascii=False, indent=2)
            st.download_button(
                label="Download JSON",
                data=session_json,
                file_name=f"session_{stats['session_id']}.json",
                mime="application/json",
            )
