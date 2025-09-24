import re
import json
from pathlib import Path
from typing import List, Dict, Tuple

import pandas as pd
import PyPDF2


ARTICLE_PATTERN = re.compile(r"(?=^Điều\s+\d+\.?$)", re.MULTILINE)
CHAPTER_SPLIT = r"\n(?=Chương\s+[IVXLC]+)"


class Chunker:
    def __init__(
        self,
        pdf_file: str,
        max_chars: int = 2000,
        overlap: int = 200,
        chapter_regex: str = CHAPTER_SPLIT,
        out_prefix: str = "QuyChe768",
        out_dir: str = ".",
    ):
        self.pdf_file = Path(pdf_file)
        self.max_chars = max_chars
        self.overlap = overlap
        self.chapter_regex = chapter_regex
        self.out_prefix = out_prefix
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def read_pdf(self, path: Path) -> str:
        reader = PyPDF2.PdfReader(str(path))
        texts = []
        for p in reader.pages:
            texts.append(p.extract_text() or "")
        return "\n".join(texts)

    @staticmethod
    def normalize_text(text: str) -> str:
        text = text.replace("\r", "")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @staticmethod
    def split_articles(chapter_text: str) -> List[Dict[str, str]]:
        parts = re.split(r"(?=^Điều\s+\d+\.?\s*.*$)", chapter_text, flags=re.MULTILINE)
        articles = []
        for seg in parts:
            if not seg.strip():
                continue
            lines = seg.splitlines()
            header = lines[0].strip() if lines else ""
            body = "\n".join(lines[1:]).strip()
            m = re.match(r"^Điều\s+(\d+)\.?\s*(.*)$", header)
            if m:
                art_no = m.group(1)
                art_title = m.group(2).strip()
            else:
                art_no, art_title = "?", header
            articles.append({"article_no": art_no, "article_title": art_title, "body": body})
        return articles

    @staticmethod
    def sliding_window_chunks(text: str, max_chars: int, overlap: int) -> List[str]:
        if len(text) <= max_chars:
            return [text]
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            chunks.append(text[start:end])
            if end >= len(text):
                break
            start = max(0, end - overlap)
        return chunks

    def run(self) -> Tuple[Path, Path, int]:
        if not self.pdf_file.exists():
            raise FileNotFoundError(f"Không tìm thấy file PDF: {self.pdf_file}")

        raw_text = self.read_pdf(self.pdf_file)
        text = self.normalize_text(raw_text)

        chapters = re.split(self.chapter_regex, text)
        rows = []
        chunk_id = 1

        for ch in chapters:
            if not ch.strip():
                continue
            articles = self.split_articles(ch)
            for art in articles:
                if not art["body"]:
                    continue
                for chunk in self.sliding_window_chunks(art["body"], self.max_chars, self.overlap):
                    rows.append(
                        {
                            "chunk_id": chunk_id,
                            "article_no": art["article_no"],
                            "article_title": art["article_title"],
                            "words": len(chunk.split()),
                            "chars": len(chunk),
                            "chunk_text": chunk,
                        }
                    )
                    chunk_id += 1

        df = pd.DataFrame(rows)

        csv_path = self.out_dir / f"{self.out_prefix}_chunks.csv"
        jsonl_path = self.out_dir / f"{self.out_prefix}_chunks.jsonl"

        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        with open(jsonl_path, "w", encoding="utf-8") as f:
            for _, row in df.iterrows():
                f.write(json.dumps(row.to_dict(), ensure_ascii=False) + "\n")

        print(f"✅ Đã xuất {len(df)} chunks vào:")
        print(f" - {csv_path}")
        print(f" - {jsonl_path}")

        return csv_path, jsonl_path, len(df)


