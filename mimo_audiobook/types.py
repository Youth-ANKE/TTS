from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class VoiceModel(Enum):
    PRESET = "mimo-v2.5-tts"
    VOICE_DESIGN = "mimo-v2.5-tts-voicedesign"
    VOICE_CLONE = "mimo-v2.5-tts-voiceclone"


class CharacterType(Enum):
    PRESET = "preset"
    VOICE_DESIGN = "voice_design"
    VOICE_CLONE = "voice_clone"


class PresetVoice(BaseModel):
    voice_id: str
    language: str
    gender: str
    description: str


class Character(BaseModel):
    name: str
    type: CharacterType
    voice: Optional[str] = None
    description: Optional[str] = None
    sample_path: Optional[str] = None
    style_instructions: str = ""
    style_tags: list[str] = Field(default_factory=list)
    enabled: bool = True

    class Config:
        use_enum_values = True


class DialogueLine(BaseModel):
    character_name: str
    text: str
    style: str = ""
    index: int = 0


class AudioSegment(BaseModel):
    character_name: str
    audio_data: bytes
    format: str = "wav"
    sample_rate: int = 24000
    index: int = 0


class Chapter(BaseModel):
    title: str
    content: str
    index: int = 0


class AudioBookConfig(BaseModel):
    api_key: str = ""
    model: VoiceModel = VoiceModel.PRESET
    sample_rate: int = 24000
    output_format: str = "wav"
    optimize_text: bool = True
    max_chunk_length: int = 500
    pause_between_lines: float = 0.3
    pause_between_chapters: float = 1.0
    default_character: str = "旁白"


class ProjectState(BaseModel):
    book_path: str = ""
    current_chapter: int = 0
    current_line: int = 0
    total_lines: int = 0
    total_chapters: int = 0
    output_dir: str = "output"
    completed_segments: list[int] = Field(default_factory=list)
    audio_files: list[str] = Field(default_factory=list)
    config: AudioBookConfig = Field(default_factory=AudioBookConfig)
    characters: list[Character] = Field(default_factory=list)
