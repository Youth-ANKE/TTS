import os
import re
from typing import List, Optional, Tuple
from loguru import logger
from .types import Chapter, DialogueLine, Character, CharacterType


class TextParser:
    @staticmethod
    def parse_txt(file_path: str, encoding: str = "utf-8") -> str:
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            logger.warning(f"UTF-8解码失败，尝试用gbk解码: {file_path}")
            with open(file_path, "r", encoding="gbk", errors="ignore") as f:
                return f.read()


class EpubParser:
    @staticmethod
    def parse(file_path: str) -> List[Chapter]:
        try:
            from ebooklib import epub
            from bs4 import BeautifulSoup
        except ImportError:
            raise ImportError("请安装依赖: pip install ebooklib beautifulsoup4")

        book = epub.read_epub(file_path)
        chapters = []
        index = 0

        for item in book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                soup = BeautifulSoup(item.content, "html.parser")
                title = soup.title.string if soup.title else f"章节 {index + 1}"
                text = soup.get_text(separator="\n", strip=True)
                if text.strip():
                    chapters.append(Chapter(title=title, content=text, index=index))
                    index += 1

        logger.info(f"解析EPUB完成，共 {len(chapters)} 章")
        return chapters


class PdfParser:
    @staticmethod
    def parse(file_path: str) -> List[Chapter]:
        try:
            from pdfminer.high_level import extract_pages
            from pdfminer.layout import LTTextContainer
        except ImportError:
            raise ImportError("请安装依赖: pip install pdfminer.six")

        pages_text = []
        for page_layout in extract_pages(file_path):
            page_text = ""
            for element in page_layout:
                if isinstance(element, LTTextContainer):
                    page_text += element.get_text()
            if page_text.strip():
                pages_text.append(page_text)

        chapters = []
        current_title = "正文"
        current_content = ""
        index = 0

        for page in pages_text:
            lines = page.split("\n")
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                if re.match(r"^(第[一二三四五六七八九十百千万\d]+[章节卷篇]|Chapter \d+)", line):
                    if current_content:
                        chapters.append(Chapter(title=current_title, content=current_content, index=index))
                        index += 1
                    current_title = line
                    current_content = ""
                else:
                    current_content += line + "\n"

        if current_content:
            chapters.append(Chapter(title=current_title, content=current_content, index=index))

        logger.info(f"解析PDF完成，共 {len(chapters)} 章")
        return chapters


class DocxParser:
    @staticmethod
    def parse(file_path: str) -> List[Chapter]:
        try:
            from docx import Document
        except ImportError:
            raise ImportError("请安装依赖: pip install python-docx")

        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

        chapters = []
        current_title = "正文"
        current_content = ""
        index = 0

        for para in paragraphs:
            if re.match(r"^(第[一二三四五六七八九十百千万\d]+[章节卷篇]|Chapter \d+)", para):
                if current_content:
                    chapters.append(Chapter(title=current_title, content=current_content, index=index))
                    index += 1
                current_title = para
                current_content = ""
            else:
                current_content += para + "\n"

        if current_content:
            chapters.append(Chapter(title=current_title, content=current_content, index=index))

        logger.info(f"解析DOCX完成，共 {len(chapters)} 章")
        return chapters


class DialogueParser:
    @staticmethod
    def extract_dialogue(
        text: str,
        characters: List[Character],
        default_character: str = "旁白"
    ) -> List[DialogueLine]:
        dialogues = []
        character_names = [c.name for c in characters if c.enabled]
        character_map = {name.lower(): name for name in character_names}

        dialogue_patterns = [
            r'(\*\*[^*]+\*\*)[:：]\s*"?([^"*]+)"?',
            r'【([^】]+)】[:：]\s*"?([^】]+)"?',
            r'([^\n：:]+)[:：]\s*"?([^\n：:]+)"?',
        ]

        lines = text.split("\n")
        line_index = 0

        for line in lines:
            line = line.strip()
            if not line:
                continue

            matched = False
            for pattern in dialogue_patterns:
                matches = re.findall(pattern, line)
                if matches:
                    for char_name, dialogue in matches:
                        char_name = char_name.strip("*【】")
                        if char_name.lower() in character_map:
                            char_name = character_map[char_name.lower()]
                        else:
                            char_name = default_character
                        if dialogue.strip():
                            dialogues.append(DialogueLine(
                                character_name=char_name,
                                text=dialogue.strip(),
                                index=line_index
                            ))
                            line_index += 1
                    matched = True
                    break

            if not matched:
                dialogues.append(DialogueLine(
                    character_name=default_character,
                    text=line,
                    index=line_index
                ))
                line_index += 1

        logger.info(f"解析对话完成，共 {len(dialogues)} 行")
        return dialogues

    @staticmethod
    def split_long_text(text: str, max_length: int = 500) -> List[str]:
        sentences = re.split(r'([。！？；\n])', text)
        chunks = []
        current_chunk = ""

        for i in range(0, len(sentences) - 1, 2):
            if i + 1 < len(sentences):
                sentence = sentences[i] + sentences[i + 1]
            else:
                sentence = sentences[i]

            if len(current_chunk) + len(sentence) <= max_length:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = sentence

        if current_chunk:
            chunks.append(current_chunk)

        return chunks


class EBookParser:
    @staticmethod
    def parse(file_path: str, format: Optional[str] = None) -> List[Chapter]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        if format is None:
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".epub":
                format = "epub"
            elif ext == ".pdf":
                format = "pdf"
            elif ext in [".docx", ".doc"]:
                format = "docx"
            else:
                format = "txt"

        if format == "epub":
            return EpubParser.parse(file_path)
        elif format == "pdf":
            return PdfParser.parse(file_path)
        elif format == "docx":
            return DocxParser.parse(file_path)
        else:
            text = TextParser.parse_txt(file_path)
            return [Chapter(title="正文", content=text, index=0)]
