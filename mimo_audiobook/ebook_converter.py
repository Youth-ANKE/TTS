import os
import re
import subprocess
from typing import List, Optional, Dict
from pathlib import Path
from loguru import logger


class EbookConverter:
    SUPPORTED_FORMATS = [".txt", ".epub", ".pdf", ".docx", ".mobi", ".azw3", ".fb2", ".html", ".rtf", ".md"]

    def __init__(self, temp_dir: str = "temp_convert"):
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def convert_to_txt(self, file_path: str) -> str:
        ext = Path(file_path).suffix.lower()

        if ext == ".txt":
            return file_path
        elif ext == ".epub":
            return self._epub_to_txt(file_path)
        elif ext == ".pdf":
            return self._pdf_to_txt(file_path)
        elif ext == ".docx":
            return self._docx_to_txt(file_path)
        elif ext == ".mobi":
            return self._mobi_to_txt(file_path)
        elif ext == ".azw3":
            return self._azw3_to_txt(file_path)
        elif ext == ".fb2":
            return self._fb2_to_txt(file_path)
        elif ext == ".html":
            return self._html_to_txt(file_path)
        elif ext == ".rtf":
            return self._rtf_to_txt(file_path)
        elif ext == ".md":
            return file_path
        else:
            raise ValueError(f"不支持的格式: {ext}")

    def _epub_to_txt(self, file_path: str) -> str:
        try:
            from mimo_audiobook.book_parser import EpubParser
            chapters = EpubParser.parse(file_path)
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                for chapter in chapters:
                    f.write(f"## {chapter.title}\n\n")
                    f.write(chapter.content)
                    f.write("\n\n")
            return str(output_path)
        except Exception as e:
            logger.error(f"EPUB转换失败: {e}")
            raise

    def _pdf_to_txt(self, file_path: str) -> str:
        try:
            from mimo_audiobook.book_parser import PdfParser
            chapters = PdfParser.parse(file_path)
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                for chapter in chapters:
                    f.write(f"## {chapter.title}\n\n")
                    f.write(chapter.content)
                    f.write("\n\n")
            return str(output_path)
        except Exception as e:
            logger.error(f"PDF转换失败: {e}")
            raise

    def _docx_to_txt(self, file_path: str) -> str:
        try:
            from mimo_audiobook.book_parser import DocxParser
            chapters = DocxParser.parse(file_path)
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
            with open(output_path, "w", encoding="utf-8") as f:
                for chapter in chapters:
                    f.write(f"## {chapter.title}\n\n")
                    f.write(chapter.content)
                    f.write("\n\n")
            return str(output_path)
        except Exception as e:
            logger.error(f"DOCX转换失败: {e}")
            raise

    def _mobi_to_txt(self, file_path: str) -> str:
        try:
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
            result = subprocess.run(
                ["ebook-convert", file_path, str(output_path)],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                raise RuntimeError(f"ebook-convert失败: {result.stderr}")
            return str(output_path)
        except FileNotFoundError:
            logger.warning("calibre的ebook-convert未安装，尝试使用其他方法")
            return self._generic_text_extraction(file_path)
        except Exception as e:
            logger.error(f"MOBI转换失败: {e}")
            raise

    def _azw3_to_txt(self, file_path: str) -> str:
        return self._mobi_to_txt(file_path)

    def _fb2_to_txt(self, file_path: str) -> str:
        try:
            from bs4 import BeautifulSoup
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            soup = BeautifulSoup(content, "xml")
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"

            with open(output_path, "w", encoding="utf-8") as f:
                for section in soup.find_all("section"):
                    title = section.find("title")
                    if title:
                        f.write(f"## {title.get_text()}\n\n")
                    for p in section.find_all("p"):
                        f.write(p.get_text() + "\n")
                    f.write("\n")

            return str(output_path)
        except Exception as e:
            logger.error(f"FB2转换失败: {e}")
            raise

    def _html_to_txt(self, file_path: str) -> str:
        try:
            from bs4 import BeautifulSoup
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            soup = BeautifulSoup(content, "html.parser")
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"

            for script in soup(["script", "style"]):
                script.decompose()

            text = soup.get_text(separator="\n", strip=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)

            return str(output_path)
        except Exception as e:
            logger.error(f"HTML转换失败: {e}")
            raise

    def _rtf_to_txt(self, file_path: str) -> str:
        try:
            import unrtf
            output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
            result = subprocess.run(
                ["unrtf", "--text", file_path],
                capture_output=True,
                text=True
            )
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(result.stdout)
            return str(output_path)
        except Exception:
            return self._generic_text_extraction(file_path)

    def _generic_text_extraction(self, file_path: str) -> str:
        with open(file_path, "rb") as f:
            raw = f.read()
        try:
            text = raw.decode("utf-8", errors="ignore")
        except:
            text = raw.decode("latin-1", errors="ignore")
        output_path = self.temp_dir / f"{Path(file_path).stem}.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text)
        return str(output_path)

    def cleanup(self):
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            logger.info("临时文件已清理")


class CoverExtractor:
    @staticmethod
    def extract_cover(file_path: str, output_dir: str = "temp") -> Optional[str]:
        ext = Path(file_path).suffix.lower()
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        if ext == ".epub":
            return CoverExtractor._epub_cover(file_path, output_dir)
        return None

    @staticmethod
    def _epub_cover(file_path: str, output_dir: Path) -> Optional[str]:
        try:
            import zipfile
            from PIL import Image
            import io

            with zipfile.ZipFile(file_path, "r") as zf:
                for name in zf.namelist():
                    if "cover" in name.lower() and any(name.endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]):
                        data = zf.read(name)
                        img = Image.open(io.BytesIO(data))
                        output_path = output_dir / "cover.jpg"
                        img.save(output_path, "JPEG", quality=85)
                        return str(output_path)

                for name in zf.namelist():
                    if name.endswith(".jpg") or name.endswith(".jpeg"):
                        data = zf.read(name)
                        img = Image.open(io.BytesIO(data))
                        if img.width > 300 and img.height > 300:
                            output_path = output_dir / "cover.jpg"
                            img.save(output_path, "JPEG", quality=85)
                            return str(output_path)

            return None
        except Exception as e:
            logger.warning(f"封面提取失败: {e}")
            return None


def get_cover_from_ebook(file_path: str) -> Optional[str]:
    return CoverExtractor.extract_cover(file_path)
