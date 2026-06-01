import os
import time
from typing import List, Optional
from pathlib import Path
from loguru import logger
from tqdm import tqdm

from .types import (
    ProjectState, AudioBookConfig, Character,
    Chapter, DialogueLine, AudioSegment
)
from .tts_client import MiMoTTSClient
from .book_parser import EBookParser, DialogueParser
from .audio_processor import AudioProcessor
from .project_manager import ProjectManager, DEFAULT_CHARACTERS


class AudioBookGenerator:
    def __init__(
        self,
        project_dir: str = ".",
        config: Optional[AudioBookConfig] = None
    ):
        self.project = ProjectManager(project_dir)
        self.config = config or self.project.load_config()
        self.characters = self.project.load_characters()
        self.processor = AudioProcessor(self.config.sample_rate)
        self.tts_client: Optional[MiMoTTSClient] = None

        if self.config.api_key:
            self.init_tts_client(self.config.api_key)

    def init_tts_client(self, api_key: str):
        self.config.api_key = api_key
        self.tts_client = MiMoTTSClient(api_key)
        self.project.save_config(self.config)
        logger.info("TTS客户端初始化完成")

    def load_book(self, book_path: str, format: Optional[str] = None) -> List[Chapter]:
        logger.info(f"正在加载书籍: {book_path}")
        chapters = EBookParser.parse(book_path, format)

        self.project.state.book_path = book_path
        self.project.state.total_chapters = len(chapters)
        self.project.state.total_lines = 0
        self.project.save_state()

        logger.info(f"加载完成，共 {len(chapters)} 章")
        return chapters

    def parse_chapter(
        self,
        chapter: Chapter
    ) -> List[DialogueLine]:
        dialogues = DialogueParser.extract_dialogue(
            chapter.content,
            self.characters,
            self.config.default_character
        )
        self.project.state.total_lines = len(dialogues)
        self.project.save_state()
        return dialogues

    def synthesize_dialogue(
        self,
        dialogue: DialogueLine,
        character: Character
    ) -> AudioSegment:
        chunks = DialogueParser.split_long_text(
            dialogue.text,
            self.config.max_chunk_length
        )

        audio_parts = []
        for chunk in chunks:
            audio_bytes = self.tts_client.synthesize(
                character,
                chunk,
                format="wav",
                optimize_text=self.config.optimize_text
            )
            audio_np = self.processor.bytes_to_numpy(audio_bytes)
            audio_np = self.processor.apply_filters(audio_np)
            audio_parts.append(audio_np)
            time.sleep(0.1)

        combined = self.processor.concatenate(audio_parts, pause_between=0.1)
        audio_bytes = self.processor.numpy_to_bytes(combined)

        return AudioSegment(
            character_name=character.name,
            audio_data=audio_bytes,
            format="wav",
            sample_rate=self.config.sample_rate,
            index=dialogue.index
        )

    def process_chapter(
        self,
        chapter: Chapter,
        output_dir: Optional[Path] = None,
        resume: bool = True
    ) -> List[Path]:
        output_dir = output_dir or self.project.output_dir
        dialogues = self.parse_chapter(chapter)

        if not self.tts_client:
            raise RuntimeError("请先初始化TTS客户端")

        character_map = {c.name: c for c in self.characters if c.enabled}
        output_files = []
        temp_files = []

        logger.info(f"开始处理章节: {chapter.title}")

        for i, dialogue in enumerate(tqdm(dialogues, desc="合成音频")):
            self.project.state.current_line = i

            if resume and i in self.project.state.completed_segments:
                temp_path = self.project.get_temp_file(f"segment_{chapter.index:03d}_{i:05d}.wav")
                if temp_path.exists():
                    temp_files.append(str(temp_path))
                    continue

            character = character_map.get(dialogue.character_name)
            if not character:
                character = character_map.get(self.config.default_character)
                if not character and self.characters:
                    character = self.characters[0]

            if not character:
                logger.warning(f"找不到角色配置，跳过: {dialogue.character_name}")
                continue

            try:
                segment = self.synthesize_dialogue(dialogue, character)
                temp_path = self.project.get_temp_file(f"segment_{chapter.index:03d}_{i:05d}.wav")

                audio_np = self.processor.bytes_to_numpy(segment.audio_data)
                self.processor.save_audio(audio_np, str(temp_path))

                temp_files.append(str(temp_path))
                self.project.state.completed_segments.append(i)
                self.project.save_state()

            except Exception as e:
                logger.error(f"合成失败 (第{i}行): {e}")
                raise

        chapter_audio = []
        for temp_file in temp_files:
            audio_np = self.processor.load_audio(temp_file)
            chapter_audio.append(audio_np)

        if chapter_audio:
            final_audio = self.processor.concatenate(
                chapter_audio,
                pause_between=self.config.pause_between_lines
            )

            safe_title = "".join(c for c in chapter.title if c.isalnum() or c in (" ", "-", "_"))
            output_path = output_dir / f"{chapter.index:03d}_{safe_title[:30]}.wav"
            self.processor.save_audio(final_audio, str(output_path))

            output_files.append(output_path)
            self.project.state.audio_files.append(str(output_path))
            self.project.save_state()

        logger.info(f"章节处理完成: {chapter.title}")
        return output_files

    def generate(
        self,
        book_path: str,
        output_path: Optional[str] = None,
        format: Optional[str] = None,
        resume: bool = True,
        combine_all: bool = True
    ) -> List[str]:
        chapters = self.load_book(book_path, format)

        all_output_files = []
        start_chapter = self.project.state.current_chapter

        for i, chapter in enumerate(chapters[start_chapter:], start=start_chapter):
            self.project.state.current_chapter = i
            chapter_files = self.process_chapter(chapter, resume=resume)
            all_output_files.extend([str(f) for f in chapter_files])
            self.project.state.completed_segments = []
            self.project.save_state()

        if combine_all and len(all_output_files) > 1:
            logger.info("正在合并所有章节...")
            all_audio = []
            for file_path in all_output_files:
                audio_np = self.processor.load_audio(file_path)
                audio_np = self.processor.add_silence(
                    audio_np,
                    after=self.config.pause_between_chapters
                )
                all_audio.append(audio_np)

            final_audio = self.processor.concatenate(all_audio, pause_between=0)
            final_output = output_path or str(self.project.get_output_file("audiobook_complete.wav"))
            self.processor.save_audio(final_audio, final_output)
            all_output_files = [final_output]

        logger.info(f"有声书生成完成！输出文件: {len(all_output_files)}")
        return all_output_files

    def add_character(self, character: Character) -> bool:
        if self.project.add_character(character):
            self.characters = self.project.load_characters()
            return True
        return False

    def remove_character(self, name: str) -> bool:
        if self.project.remove_character(name):
            self.characters = self.project.load_characters()
            return True
        return False

    def list_characters(self) -> List[Character]:
        return [c for c in self.characters if c.enabled]

    def preview_character(
        self,
        character_name: str,
        text: str = "这是一段测试文本，用于试听音色效果。"
    ) -> str:
        character_map = {c.name: c for c in self.characters}
        character = character_map.get(character_name)
        if not character:
            raise ValueError(f"找不到角色: {character_name}")

        if not self.tts_client:
            raise RuntimeError("请先初始化TTS客户端")

        audio_bytes = self.tts_client.synthesize(character, text)
        output_path = self.project.get_temp_file(f"preview_{character_name}.wav")
        audio_np = self.processor.bytes_to_numpy(audio_bytes)
        self.processor.save_audio(audio_np, str(output_path))
        return str(output_path)

    def reset_progress(self):
        self.project.reset_state()
        self.project.clear_temp()
        logger.info("进度已重置")
