import json
import logging
from pathlib import Path
from typing import List

from config import settings
from database import get_connection
from llm.openai_client import openai_client

def _embed(text: str) -> List[float]:
    """Tạo embedding vector cho text"""
    resp = openai_client.embeddings.create(
        model="openai/text-embedding-3-small",
        input=text.strip(),
    )
    return resp.data[0].embedding


def _vec_to_pg(v: List[float]) -> str:
    """Chuyển đổi vector thành format PostgreSQL"""
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def create_vector_table(table_name: str = "quyche768", use_hnsw: bool = True):

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector")

        # Tạo bảng
        cur.execute(
            f"""
            CREATE TABLE {table_name} (
                id SERIAL PRIMARY KEY,
                chunk_id INTEGER,
                article_no VARCHAR(50),
                article_title TEXT,
                words INTEGER,
                chars INTEGER, 
                chunk_text TEXT NOT NULL,
                embedding vector(1536),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        cur.execute(
                f"""
                CREATE INDEX idx_{table_name}_embedding_hnsw
                ON {table_name} USING hnsw (embedding vector_cosine_ops)
                WITH (m = 8, ef_construction = 24);
            """
            )

        conn.commit()

    except Exception as e:
        conn.rollback()
        print(f"❌ Lỗi tạo bảng: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def add_data_in_database(
    jsonl_file: str, table_name: str = "quyche768", batch_size: int = 50
):
    """
    Đọc chunks từ file JSONL và insert vào pgvector database

    Args:
        jsonl_file: Đường dẫn file JSONL output từ Chunker
        table_name: Tên bảng trong database
        batch_size: Số lượng record insert mỗi batch
    """
    jsonl_path = Path(jsonl_file)
    if not jsonl_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {jsonl_file}")

    conn = get_connection()
    cur = conn.cursor()

    try:
        chunks_data = []

        # Đọc chunks từ JSONL
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                try:
                    chunk = json.loads(line.strip())
                    chunks_data.append(chunk)
                    print(f"Đọc chunk {line_no}: {chunk['chunk_id']}")
                except json.JSONDecodeError as e:
                    print(f"Lỗi parse JSON ở dòng {line_no}: {e}")
                    continue


        total_inserted = 0
        for i in range(0, len(chunks_data), batch_size):
            batch = chunks_data[i : i + batch_size]
            batch_inserted = 0

            try:
                for chunk in batch:
                    try:
                        cur.execute(f"SAVEPOINT chunk_{chunk['chunk_id']}")

                        embedding = _embed(chunk["chunk_text"])
                        embedding_pg = _vec_to_pg(embedding)

                        # Insert vào database
                        cur.execute(
                            f"""
                            INSERT INTO {table_name} 
                            (chunk_id, article_no, article_title, words, chars, chunk_text, embedding)
                            VALUES (%s, %s, %s, %s, %s, %s, %s::vector)
                        """,
                            (
                                chunk["chunk_id"],
                                chunk["article_no"],
                                chunk["article_title"],
                                chunk["words"],
                                chunk["chars"],
                                chunk["chunk_text"],
                                embedding_pg,
                            ),
                        )

                        # Release savepoint nếu thành công
                        cur.execute(f"RELEASE SAVEPOINT chunk_{chunk['chunk_id']}")
                        batch_inserted += 1

                    except Exception as e:
                        print(f"Lỗi insert chunk {chunk['chunk_id']}: {e}")
                        continue

                conn.commit()
                total_inserted += batch_inserted
                print(
                    f"Đã insert batch {i//batch_size + 1}: {batch_inserted}/{len(batch)} chunks"
                )

            except Exception as e:
                print(f"❌ Lỗi batch {i//batch_size + 1}: {e}")
                conn.rollback()
                continue

        print(
            f"🎉 Hoàn thành! Đã insert {total_inserted}/{len(chunks_data)} chunks vào {table_name}"
        )

    except Exception as e:
        conn.rollback()
        print(f"Lỗi insert chunks: {e}")
        raise
    finally:
        cur.close()
        conn.close()



def search_hnsw(
    query: str, k: int = 5, table_name: str = "quyche768", ef_search: int = 32
):

    try:
        embedding = _embed(query)
        embedding_pg = _vec_to_pg(embedding)

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute(f"SET hnsw.ef_search = {ef_search};")

            # Search query
            cur.execute(
                f"""
                SELECT id, chunk_text, article_no, article_title, 
                       1 - (embedding <=> %s::vector) as similarity,
                       embedding <=> %s::vector as distance
                FROM {table_name}
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> %s::vector
                LIMIT %s;
            """,
                (embedding_pg, embedding_pg, embedding_pg, k),
            )

            results = cur.fetchall()
            return results

        finally:
            cur.close()
            conn.close()

    except Exception as e:
        logging.error(f"Lỗi HNSW search: {e}")
        return []
