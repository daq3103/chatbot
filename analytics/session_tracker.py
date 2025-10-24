import json
import os
from datetime import datetime


class SessionTracker:
    def __init__(self):
        self.current_session = {
            "session_id": None,
            "start_time": None,
            "messages": [],
            "questions": {}
        }

    def start_new_session(self, session_id: str):
        """Bắt đầu session mới"""
        self.current_session = {
            "session_id": session_id,
            "start_time": datetime.now().isoformat(), 
            "messages": [],
            "questions": {}
        }

    def track_message(self, message_type: str, content: str, response_time_ms: int = None):
        """Track tin nhắn"""
        message = {
            "type": message_type,
            "content": content[:100] + "..." if len(content) > 100 else content,
            "time": datetime.now().strftime("%H:%M:%S"),
            "response_ms": response_time_ms
        }
        self.current_session["messages"].append(message)

    def track_question(self, question_text: str, response_time_ms: int):
        """Track câu hỏi"""
        key = question_text.lower().strip()
        
        if key in self.current_session["questions"]:
            self.current_session["questions"][key]["count"] += 1
            self.current_session["questions"][key]["times"].append(response_time_ms)
        else:
            self.current_session["questions"][key] = {
                "question": question_text,
                "count": 1,
                "times": [response_time_ms]
            }

    def get_stats(self):
        """Lấy thống kê cơ bản"""
        if not self.current_session["session_id"]:
            return None
        # Tính thời gian session
        start = datetime.fromisoformat(self.current_session["start_time"])
        duration = (datetime.now() - start).total_seconds()
        
        # Tính avg response time
        all_times = [m["response_ms"] for m in self.current_session["messages"] 
                    if m["response_ms"] is not None]
        avg_time = sum(all_times) / len(all_times) if all_times else 0
        
        return {
            "session_id": self.current_session["session_id"],
            "duration_seconds": round(duration, 1),
            "total_messages": len(self.current_session["messages"]),
            "total_questions": len(self.current_session["questions"]),
            "avg_response_time": round(avg_time, 0)
        }

    def get_popular_questions(self, limit: int = 5):
        """Lấy câu hỏi phổ biến"""
        questions = []
        for q_data in self.current_session["questions"].values():
            avg_time = sum(q_data["times"]) / len(q_data["times"])
            questions.append({
                "question": q_data["question"],
                "count": q_data["count"],
                "avg_time": round(avg_time, 0)
            })
        
        questions.sort(key=lambda x: x["count"], reverse=True)
        return questions[:limit]

    def get_recent_messages(self, limit: int = 10):
        """Lấy tin nhắn gần đây"""
        return self.current_session["messages"][-limit:]

    def clear_session(self):
        """Xóa session"""
        self.current_session = {
            "session_id": None,
            "start_time": None,
            "messages": [],
            "questions": {}
        }


# Global instance
session_tracker = SessionTracker()
