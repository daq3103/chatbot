# evaluation/dashboard.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import os


def _load_evaluation_report(file_path: str):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def show_evaluation_dashboard():
    st.title("Báo cáo đánh giá RAG")

    st.sidebar.header("Báo cáo đã lưu")
    saved_dir = "evaluation_reports"
    saved_reports = []
    if os.path.exists(saved_dir):
        saved_reports = [f for f in os.listdir(saved_dir) if f.endswith(".json")]
        saved_reports.sort(reverse=True)

    if not saved_reports:
        st.info("Chưa có báo cáo nào trong thư mục `evaluation_reports/`.")
        st.stop()

    report_name = st.sidebar.selectbox("Chọn báo cáo", saved_reports, index=0)
    report_path = os.path.join(saved_dir, report_name)

    report = _load_evaluation_report(report_path)
    if not report:
        st.error("Không đọc được báo cáo.")
        st.stop()

    st.subheader(f"📄 Báo cáo: `{report_name}`")

    summary = report.get("evaluation_summary", {})
    avg_metrics = summary.get("average_metrics", {})
    detailed = report.get("detailed_results", [])

    if avg_metrics:
        st.subheader("Điểm trung bình")
        cols = st.columns(min(4, len(avg_metrics)))
        items = list(avg_metrics.items())
        for i, (k, v) in enumerate(items):
            with cols[i % 4]:
                st.metric(k.replace("_", " ").title(), f"{float(v):.3f}")

        fig_radar = go.Figure()
        fig_radar.add_trace(
            go.Scatterpolar(
                r=[float(v) for _, v in items],
                theta=[k.replace("_", " ").title() for k, _ in items],
                fill="toself",
                name="RAGAS Performance",
            )
        )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
            showlegend=True,
            title="RAGAS Metrics Overview",
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # ---- Detailed table
    if detailed:
        st.subheader("Kết quả chi tiết")
        df = pd.DataFrame(detailed)

        # Rút gọn hiển thị câu hỏi
        if "question" in df.columns:
            df_display = df.copy()
            df_display["question"] = (
                df_display["question"].astype(str).str.slice(0, 80) + "..."
            )
            st.dataframe(df_display, use_container_width=True)
        else:
            st.dataframe(df, use_container_width=True)

        # Biểu đồ thời gian phản hồi (nếu có)
        if "response_time_ms" in df.columns:
            st.subheader("⏱️ Phân phối thời gian phản hồi")
            fig_time = px.histogram(
                df, x="response_time_ms", title="Response Time Distribution (ms)"
            )
            st.plotly_chart(fig_time, use_container_width=True)

        st.subheader("📥 Tải report JSON")
        st.download_button(
            label="Tải report JSON",
            data=json.dumps(report, ensure_ascii=False, indent=2),
            file_name=report_name,
            mime="application/json",
        )
