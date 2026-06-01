import os
import base64
from typing import Optional, Dict, Any, Iterator
from loguru import logger
from openai import OpenAI
import numpy as np
from .types import VoiceModel, Character, CharacterType


PRESET_VOICES: Dict[str, Dict[str, str]] = {
    "冰糖": {"language": "中文", "gender": "女性", "description": "清脆甜美，适合旁白"},
    "茉莉": {"language": "中文", "gender": "女性", "description": "温柔知性，适合对话"},
    "苏打": {"language": "中文", "gender": "男性", "description": "阳光活力，适合年轻角色"},
    "白桦": {"language": "中文", "gender": "男性", "description": "沉稳磁性，适合成熟角色"},
    "Mia": {"language": "英文", "gender": "女性", "description": "活泼甜美"},
    "Chloe": {"language": "英文", "gender": "女性", "description": "优雅成熟"},
    "Milo": {"language": "英文", "gender": "男性", "description": "温暖亲切"},
    "Dean": {"language": "英文", "gender": "男性", "description": "低沉磁性"},
}


class MiMoTTSClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.xiaomimimo.com/v1"
        )
        logger.info("MiMo TTS 客户端初始化完成")

    def synthesize_preset(
        self,
        text: str,
        voice: str = "冰糖",
        style: str = "",
        format: str = "wav",
        optimize_text: bool = True
    ) -> bytes:
        user_content = style if style else "自然流畅的语音"
        messages = [
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": text}
        ]

        try:
            logger.debug(f"使用预置音色 {voice} 合成: {text[:50]}...")
            completion = self.client.chat.completions.create(
                model=VoiceModel.PRESET.value,
                messages=messages,
                audio={
                    "format": format,
                    "voice": voice,
                    "optimize_text_preview": optimize_text
                }
            )
            audio_data = base64.b64decode(completion.choices[0].message.audio["data"])
            logger.debug(f"合成完成，音频大小: {len(audio_data)} bytes")
            return audio_data
        except Exception as e:
            logger.error(f"预置音色合成失败: {e}")
            raise

    def synthesize_voice_design(
        self,
        voice_description: str,
        text: str,
        format: str = "wav",
        optimize_text: bool = True
    ) -> bytes:
        try:
            logger.debug(f"使用音色设计合成: {text[:50]}...")
            completion = self.client.chat.completions.create(
                model=VoiceModel.VOICE_DESIGN.value,
                messages=[
                    {"role": "user", "content": voice_description},
                    {"role": "assistant", "content": text}
                ],
                audio={
                    "format": format,
                    "optimize_text_preview": optimize_text
                }
            )
            return base64.b64decode(completion.choices[0].message.audio["data"])
        except Exception as e:
            logger.error(f"音色设计合成失败: {e}")
            raise

    def synthesize_voice_clone(
        self,
        audio_sample_path: str,
        text: str,
        format: str = "wav",
        optimize_text: bool = True
    ) -> bytes:
        try:
            with open(audio_sample_path, "rb") as f:
                audio_base64 = base64.b64encode(f.read()).decode()

            logger.debug(f"使用音色克隆合成: {text[:50]}...")
            completion = self.client.chat.completions.create(
                model=VoiceModel.VOICE_CLONE.value,
                messages=[
                    {"role": "user", "content": "请用这个音色朗读"},
                    {"role": "assistant", "content": text}
                ],
                audio={
                    "format": format,
                    "audio_input": {"data": audio_base64},
                    "optimize_text_preview": optimize_text
                }
            )
            return base64.b64decode(completion.choices[0].message.audio["data"])
        except Exception as e:
            logger.error(f"音色克隆合成失败: {e}")
            raise

    def synthesize(
        self,
        character: Character,
        text: str,
        format: str = "wav",
        optimize_text: bool = True
    ) -> bytes:
        if character.type == CharacterType.PRESET:
            return self.synthesize_preset(
                text=text,
                voice=character.voice or "冰糖",
                style=character.style_instructions,
                format=format,
                optimize_text=optimize_text
            )
        elif character.type == CharacterType.VOICE_DESIGN:
            if not character.description:
                raise ValueError("音色描述不能为空")
            return self.synthesize_voice_design(
                voice_description=character.description,
                text=text,
                format=format,
                optimize_text=optimize_text
            )
        elif character.type == CharacterType.VOICE_CLONE:
            if not character.sample_path or not os.path.exists(character.sample_path):
                raise ValueError(f"音频样本文件不存在: {character.sample_path}")
            return self.synthesize_voice_clone(
                audio_sample_path=character.sample_path,
                text=text,
                format=format,
                optimize_text=optimize_text
            )
        else:
            raise ValueError(f"不支持的角色类型: {character.type}")


def get_preset_voices() -> Dict[str, Dict[str, str]]:
    return PRESET_VOICES
