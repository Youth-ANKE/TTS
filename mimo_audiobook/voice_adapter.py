import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class CharacterProfile:
    name: str
    personality: str
    speaking_style: str
    age_range: str
    dialect: Optional[str] = None
    common_phrases: List[str] = None
    speech_pattern: str = ""

    def __post_init__(self):
        if self.common_phrases is None:
            self.common_phrases = []


PERSONALITY_TEMPLATES = {
    "活泼开朗": {
        "traits": ["乐观", "热情", "爱笑", "话多"],
        "speaking_patterns": ["！", "呀", "嘛", "好嘞"],
        "emotion_tendencies": ["开心", "兴奋", "好奇"]
    },
    "沉稳内敛": {
        "traits": ["冷静", "思考", "稳重", "寡言"],
        "speaking_patterns": ["。", "……", "嗯"],
        "emotion_tendencies": ["平静", "沉思", "严肃"]
    },
    "傲娇": {
        "traits": ["嘴硬", "心软", "别扭", "高冷"],
        "speaking_patterns": ["哼", "才不是", "随便"],
        "emotion_tendencies": ["害羞", "口是心非", "别扭"]
    },
    "腹黑": {
        "traits": ["深沉", "算计", "狡猾", "阴险"],
        "speaking_patterns": ["呵", "有意思", "你懂的"],
        "emotion_tendencies": ["冷漠", "得意", "阴沉"]
    },
    "温柔体贴": {
        "traits": ["善良", "关心", "细腻", "包容"],
        "speaking_patterns": ["别担心", "没关系的", "乖"],
        "emotion_tendencies": ["温柔", "关怀", "心疼"]
    },
    "暴躁易怒": {
        "traits": ["冲动", "易怒", "直率", "暴脾气"],
        "speaking_patterns": ["！", "！！", "给我闭嘴"],
        "emotion_tendencies": ["愤怒", "急躁", "不满"]
    },
    "高冷神秘": {
        "traits": ["疏离", "神秘", "高傲", "寡言"],
        "speaking_patterns": ["……", "无可奉告", "与我无关"],
        "emotion_tendencies": ["冷漠", "淡然", "疏离"]
    },
    "话痨": {
        "traits": ["健谈", "八卦", "好奇", "啰嗦"],
        "speaking_patterns": ["话说", "你知道吗", "然后呢"],
        "emotion_tendencies": ["好奇", "八卦", "兴奋"]
    }
}


class CharacterVoiceAdapter:
    def __init__(self):
        self.personality_templates = PERSONALITY_TEMPLATES

    def create_profile(
        self,
        name: str,
        personality: str,
        age_range: str = "青年",
        dialect: Optional[str] = None
    ) -> CharacterProfile:
        return CharacterProfile(
            name=name,
            personality=personality,
            speaking_style=self.personality_templates.get(personality, {}).get("traits", []),
            age_range=age_range,
            dialect=dialect
        )

    def adapt_text(
        self,
        text: str,
        profile: CharacterProfile,
        target_emotion: Optional[str] = None
    ) -> str:
        adapted = text

        if profile.dialect:
            adapted = self._apply_dialect(adapted, profile.dialect)

        if profile.personality in self.personality_templates:
            patterns = self.personality_templates[profile.personality]["speaking_patterns"]
            adapted = self._apply_speaking_patterns(adapted, patterns)

        if target_emotion:
            adapted = self._apply_emotion(adapted, target_emotion)

        return adapted

    def _apply_dialect(self, text: str, dialect: str) -> str:
        dialect_replacements = {
            "东北话": {
                "的": "嘚", "什么": "啥", "不知道": "不知道",
                "非常好": "贼好", "很": "老鼻子",
                "说话": "唠嗑", "特别": "嘎嘎",
            },
            "四川话": {
                "好的": "要得", "很": "硬是",
                "什么": "啥子", "这里": "这儿",
                "舒服": "巴适", "可以": "要得",
            },
            "河南话": {
                "我": "俺", "你": "恁",
                "非常": "可", "行": "中",
                "什么": "啥", "不知道": "不咋",
            },
            "粤语": {
                "什么": "咩", "不要": "唔好",
                "不知道": "唔知", "我": "我",
                "很": "好", "的": "嘅",
            },
            "台湾腔": {
                "呀": "啦", "啊": "哦",
                "呢": "呀", "吧": "嘛",
            }
        }

        replacements = dialect_replacements.get(dialect, {})
        result = text
        for old, new in replacements.items():
            if old in result:
                result = result.replace(old, new)

        return result

    def _apply_speaking_patterns(self, text: str, patterns: List[str]) -> str:
        if not patterns:
            return text

        if "！" in patterns and not any(p in text for p in patterns[:2]):
            if len(text) < 20 and not text.endswith(("。", "！", "？")):
                text = text.rstrip("。") + "！"

        return text

    def _apply_emotion(self, text: str, emotion: str) -> str:
        emotion_markers = {
            "开心": ["！", "~", "呀"],
            "悲伤": ["……", "。", "啊"],
            "愤怒": ["！", "！！", "给我"],
            "惊讶": ["？！", "什么", "竟然"],
            "温柔": ["~", "乖", "亲爱的"],
        }

        markers = emotion_markers.get(emotion, [])
        if markers and len(text) < 30 and text[-1] == "。":
            text = text[:-1] + markers[0]

        return text

    def generate_character_intro(
        self,
        profile: CharacterProfile,
        scene: str = ""
    ) -> str:
        parts = []

        parts.append(f"角色：{profile.name}")

        traits = ", ".join(profile.speaking_style[:3]) if profile.speaking_style else "普通"
        parts.append(f"性格：{traits}")

        if profile.age_range:
            parts.append(f"年龄：{profile.age_range}")

        if profile.dialect:
            parts.append(f"方言：{profile.dialect}")

        if scene:
            parts.append(f"场景：{scene}")

        return "\n".join(parts)


class TextPolisher:
    def __init__(self):
        self.ellipsis_pattern = re.compile(r'\.{3,}')
        self.quote_pattern = re.compile(r'["""\'\'\'《》<>「」『』]')

    def polish_for_tts(self, text: str, add_pauses: bool = True) -> str:
        polished = text

        polished = self._fix_punctuation(polished)

        if add_pauses:
            polished = self._add_pause_markers(polished)

        polished = self._normalize_whitespace(polished)

        return polished

    def _fix_punctuation(self, text: str) -> str:
        text = self.ellipsis_pattern.sub('……', text)

        replacements = {
            '"': '"',
            '"': '"',
            '\u201c': '\u2018',
            '\u201d': '\u2019',
            '\u300c': '"',
            '\u300d': '"',
        }
        for old, new in replacements.items():
            text = text.replace(old, new)

        return text

    def _add_pause_markers(self, text: str) -> str:
        pause_phrases = ["然而", "但是", "不过", "然而", "紧接着", "于是"]

        for phrase in pause_phrases:
            if phrase in text:
                text = text.replace(phrase, f"{phrase}，")

        return text

    def _normalize_whitespace(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()

    def split_into_sentences(self, text: str) -> List[str]:
        sentences = re.split(r'([。！？\n])', text)
        result = []

        for i in range(0, len(sentences) - 1, 2):
            if i + 1 < len(sentences):
                sentence = sentences[i] + sentences[i + 1]
            else:
                sentence = sentences[i]
            if sentence.strip():
                result.append(sentence.strip())

        return result

    def detect_dialogue_style(self, text: str) -> str:
        has_quotes = bool(self.quote_pattern.search(text))
        has_marks = "**" in text or "【" in text

        if "！" in text or "呀" in text or "嘛" in text:
            return "活泼"
        elif "……" in text or "沉默" in text:
            return "沉稳"
        elif has_quotes or has_marks:
            return "剧本"
        else:
            return "叙述"


class VoiceRhythmOptimizer:
    def __init__(self):
        self.punctuation_pauses = {
            "。": 0.3,
            "，": 0.2,
            "！": 0.4,
            "？": 0.4,
            "……": 0.6,
            "\n": 0.5,
        }

    def estimate_duration(self, text: str, words_per_minute: float = 300) -> float:
        char_count = len(text.replace(" ", ""))
        minutes = char_count / words_per_minute
        return minutes * 60

    def suggest_pace(self, text: str) -> Dict:
        char_count = len(text)

        if char_count < 50:
            pace = "慢速"
            pause_multiplier = 1.5
        elif char_count < 150:
            pace = "中速"
            pause_multiplier = 1.0
        else:
            pace = "快速"
            pause_multiplier = 0.8

        return {
            "pace": pace,
            "pause_multiplier": pause_multiplier,
            "suggested_wpm": {
                "慢速": 200,
                "中速": 300,
                "快速": 400
            }[pace],
            "estimated_seconds": self.estimate_duration(text, {
                "慢速": 200,
                "中速": 300,
                "快速": 400
            }[pace])
        }

    def generate_rhythm_guide(self, text: str) -> List[Dict]:
        sentences = []
        current = ""
        last_end = 0

        for i, char in enumerate(text):
            if char in self.punctuation_pauses:
                current += char
                pause = self.punctuation_pauses[char]

                sentences.append({
                    "text": current.strip(),
                    "pause_after": pause,
                    "position": (last_end, i + 1)
                })
                current = ""
                last_end = i + 1

        if current.strip():
            sentences.append({
                "text": current.strip(),
                "pause_after": 0,
                "position": (last_end, len(text))
            })

        return sentences


def create_character_profile(
    name: str,
    personality: str,
    **kwargs
) -> CharacterProfile:
    adapter = CharacterVoiceAdapter()
    return adapter.create_profile(name, personality, **kwargs)


def polish_text_for_tts(text: str, optimize_rhythm: bool = True) -> str:
    polisher = TextPolisher()
    polished = polisher.polish_for_tts(text)

    if optimize_rhythm:
        rhythm = VoiceRhythmOptimizer()
        pace_info = rhythm.suggest_pace(text)
        return f"[语速建议: {pace_info['pace']}]\n{polished}"

    return polished
