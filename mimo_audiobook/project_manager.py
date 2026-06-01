import os
import json
import pickle
from typing import Optional, Dict, Any
from pathlib import Path
from loguru import logger
from .types import ProjectState, AudioBookConfig, Character, CharacterType


DEFAULT_CHARACTERS = [
    Character(
        name="旁白",
        type=CharacterType.PRESET,
        voice="冰糖",
        style_instructions="叙述语调，平稳自然"
    ),
    Character(
        name="小明",
        type=CharacterType.PRESET,
        voice="苏打",
        style_instructions="年轻男性，活力充沛"
    ),
    Character(
        name="小红",
        type=CharacterType.PRESET,
        voice="茉莉",
        style_instructions="温柔女性，情感细腻"
    ),
]

VOICE_DESIGN_TEMPLATES = {
    "老爷爷": "一位年迈的老先生，说带北方口音的普通话，语速缓慢而沉稳，嗓音略带沙哑和沧桑感。",
    "老奶奶": "慈祥的老奶奶，说略带南方口音的普通话，声音温和轻柔，语速较慢。",
    "小男孩": "七八岁的小男孩，声音稚嫩清脆，充满好奇和活力。",
    "小女孩": "七八岁的小女孩，声音甜美活泼，带着一点小俏皮。",
    "御姐": "成熟优雅的御姐音，说话从容不迫，语调微冷但不失温柔。",
    "大叔": "成熟稳重的中年大叔音，低沉浑厚，说话慢条斯理。",
    "新闻主播": "专业播音员的声音，吐字清晰标准，语调平稳庄重。",
    "评书先生": "传统评书艺人的腔调，语言生动幽默，善于模仿。",
    "深夜电台": "深夜电台主持人，嗓音低沉温柔，像在黑暗中陪伴。",
    "古装美人": "古典优雅的女性声音，说话文雅得体，温婉贤淑。",
}


class ProjectManager:
    def __init__(self, project_dir: str = "."):
        self.project_dir = Path(project_dir)
        self.state_file = self.project_dir / ".audiobook_state"
        self.config_file = self.project_dir / "config.json"
        self.characters_file = self.project_dir / "characters.json"
        self.output_dir = self.project_dir / "output"
        self.temp_dir = self.project_dir / "temp"

        self._init_directories()
        self.state = self._load_state()

    def _init_directories(self):
        self.project_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def _load_state(self) -> ProjectState:
        if self.state_file.exists():
            try:
                with open(self.state_file, "rb") as f:
                    return pickle.load(f)
            except Exception as e:
                logger.warning(f"加载状态失败: {e}")
        return ProjectState()

    def save_state(self):
        with open(self.state_file, "wb") as f:
            pickle.dump(self.state, f)
        logger.debug("状态已保存")

    def load_config(self) -> AudioBookConfig:
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    config_data = json.load(f)
                    return AudioBookConfig(**config_data)
            except Exception as e:
                logger.warning(f"加载配置失败: {e}")
        return AudioBookConfig()

    def save_config(self, config: AudioBookConfig):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config.model_dump(), f, ensure_ascii=False, indent=2)
        logger.info(f"配置已保存到 {self.config_file}")

    def load_characters(self) -> list[Character]:
        if self.characters_file.exists():
            try:
                with open(self.characters_file, "r", encoding="utf-8") as f:
                    chars_data = json.load(f)
                    return [Character(**d) for d in chars_data]
            except Exception as e:
                logger.warning(f"加载角色失败: {e}")
        return DEFAULT_CHARACTERS.copy()

    def save_characters(self, characters: list[Character]):
        with open(self.characters_file, "w", encoding="utf-8") as f:
            chars_data = [c.model_dump() for c in characters]
            json.dump(chars_data, f, ensure_ascii=False, indent=2)
        logger.info(f"角色配置已保存到 {self.characters_file}")

    def add_character(self, character: Character) -> bool:
        characters = self.load_characters()
        existing = [c for c in characters if c.name == character.name]
        if existing:
            logger.warning(f"角色已存在: {character.name}")
            return False
        characters.append(character)
        self.save_characters(characters)
        return True

    def remove_character(self, name: str) -> bool:
        characters = self.load_characters()
        new_chars = [c for c in characters if c.name != name]
        if len(new_chars) == len(characters):
            return False
        self.save_characters(new_chars)
        return True

    def get_temp_file(self, name: str) -> Path:
        return self.temp_dir / name

    def get_output_file(self, name: str) -> Path:
        return self.output_dir / name

    def list_output_files(self) -> list[Path]:
        return list(self.output_dir.glob("*.wav")) + list(self.output_dir.glob("*.mp3"))

    def clear_temp(self):
        for f in self.temp_dir.glob("*"):
            if f.is_file():
                f.unlink()
        logger.info("临时文件已清理")

    def reset_state(self):
        if self.state_file.exists():
            self.state_file.unlink()
        self.state = ProjectState()
        logger.info("状态已重置")
