from pathlib import Path

from data.chunking import Chunker
from database.vector_store import (
    create_vector_table,
    add_data_in_database,
)


def main():

    # Kiểm tra file PDF
    path_chunk = Path('./data/chunk_output/quyche768_chunks.json')
    if not path_chunk.exists():
        print(f"Không tìm thấy file PDF: {path_chunk}")
        return


    try:

        # Chunking PDF
        print(f"\n chunking PDF...")
        chunker = Chunker(
            pdf_file=str(path_chunk),
            max_chars=500,
            overlap=50,
            out_prefix=f"{path_chunk.stem}",
            out_dir="./chunks_output",
        )

        jsonl_path = chunker.run()

        # Insert vào database
        print(f"\nInsert chunks vào database...")
        add_data_in_database(
            jsonl_file=str(jsonl_path),
            table_name="quyche768",
            batch_size=50,
        )

        print(f"\Hoàn thành! Dữ liệu đã được import vào bảng")

    except Exception as e:
        print(f"Lỗi: {e}")
        raise


if __name__ == "__main__":
    main()
