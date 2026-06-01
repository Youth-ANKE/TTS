import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class StyleTag:
    tag: str
    category: str
    confidence: float = 1.0


EMOTION_KEYWORDS = {
    "开心": ["开心", "高兴", "快乐", "愉快", "兴奋", "欢乐", "喜悦", "欢快"],
    "悲伤": ["悲伤", "难过", "伤心", "痛苦", "哭泣", "流泪", "哽咽", "沮丧"],
    "愤怒": ["愤怒", "生气", "恼火", "发怒", "气愤", "暴怒", "恼怒"],
    "恐惧": ["害怕", "恐惧", "惊恐", "畏惧", "胆怯", "发抖"],
    "惊讶": ["惊讶", "吃惊", "震惊", "意外", "惊叹", "诧异"],
    "平静": ["平静", "淡定", "冷静", "沉稳", "安宁", "平和"],
    "温柔": ["温柔", "温和", "柔和", "轻柔", "温情", "体贴"],
    "兴奋": ["兴奋", "激动", "亢奋", "热血", "激昂"],
    "委屈": ["委屈", "冤枉", "憋屈", "不平", "申诉"],
    "无奈": ["无奈", "无可奈何", "无能为力", "束手无策"],
    "紧张": ["紧张", "忐忑", "不安", "焦虑", "慌"],
    "疲惫": ["疲惫", "疲倦", "累", "困", "无力", "疲劳"],
}

DIALECT_PATTERNS = {
    "东北话": ["咋", "嘎嘎", "整", "唠", "贼", "老鼻子", "唠嗑", "可劲儿"],
    "四川话": ["要得", "巴适", "安逸", "晓得", "爪子", "哈", "咯"],
    "河南话": ["中", "得劲儿", "俺", "恁", "那货", "俺嘞"],
    "粤语": ["咩", "吖", "喎", "嘅", "俾", "咁", "噶"],
    "台湾腔": ["啦", "哦", "嘛", "耶", "好嘞", "这样子"],
}

VOICE_CHARACTERISTICS = {
    "磁性": ["低沉", "沙哑", "性感", "撩人", "醇厚"],
    "清亮": ["清脆", "明亮", "清亮", "清澈", "纯净"],
    "甜美": ["甜美", "可爱", "软糯", "娇嫩", "稚嫩"],
    "醇厚": ["浑厚", "沉稳", "厚重", "饱满", "有力"],
    "空灵": ["空灵", "飘渺", "虚幻", "缥缈", "神秘"],
    "苍老": ["苍老", "沙哑", "沧桑", "年迈", "浑浊"],
}

COMPLEX_EMOTIONS = {
    "压抑的愤怒": ["忍住", "强压", "憋", "隐忍", "克制"],
    "带着哽咽的笑意": ["苦笑", "强笑", "笑着哭", "含着泪"],
    "温柔但疲惫": ["叹气", "无力", "勉强", "困倦", "憔悴"],
    "狂躁中的温柔": ["暴怒", "抓狂", "烦躁", "温柔"],
    "冷漠的关心": ["假装", "冷淡", "嘴硬", "心软"],
    "欲言又止": ["欲言又止", "话到嘴边", "犹豫", "停顿"],
}

AUDIO_TAGS = {
    "语速": ["快", "慢", "急促", "缓慢", "流畅", "顿", "拖长音"],
    "呼吸": ["深呼吸", "叹气", "长叹", "喘息", "屏息", "吸气"],
    "情绪状态": ["紧张", "害怕", "激动", "委屈", "撒娇", "心虚", "震惊"],
    "语音特征": ["颤抖", "变调", "破音", "鼻音", "气声", "沙哑"],
    "哭笑表达": ["笑", "轻笑", "大笑", "冷笑", "抽泣", "呜咽", "哽咽"],
}


class SmartStyleGenerator:
    def __init__(self):
        self.emotion_keywords = EMOTION_KEYWORDS
        self.dialect_patterns = DIALECT_PATTERNS
        self.voice_chars = VOICE_CHARACTERISTICS
        self.complex_emotions = COMPLEX_EMOTIONS
        self.audio_tags = AUDIO_TAGS

    def analyze_text(self, text: str) -> Dict:
        result = {
            "basic_emotion": None,
            "complex_emotion": None,
            "dialect": None,
            "voice_type": None,
            "audio_effects": [],
            "confidence": 0.0,
            "suggested_tags": []
        }

        result["basic_emotion"] = self._detect_basic_emotion(text)
        result["complex_emotion"] = self._detect_complex_emotion(text)
        result["dialect"] = self._detect_dialect(text)
        result["voice_type"] = self._detect_voice_type(text)
        result["audio_effects"] = self._detect_audio_effects(text)

        total_confidence = sum([
            result["basic_emotion"] is not None,
            result["complex_emotion"] is not None,
            result["dialect"] is not None,
            result["voice_type"] is not None,
        ])
        result["confidence"] = total_confidence / 4.0

        result["suggested_tags"] = self._generate_tags(result)
        return result

    def _detect_basic_emotion(self, text: str) -> Optional[str]:
        max_score = 0
        detected_emotion = None

        for emotion, keywords in self.emotion_keywords.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > max_score:
                max_score = score
                detected_emotion = emotion

        return detected_emotion if max_score > 0 else None

    def _detect_complex_emotion(self, text: str) -> Optional[str]:
        for emotion, keywords in self.complex_emotions.items():
            if any(kw in text for kw in keywords):
                return emotion
        return None

    def _detect_dialect(self, text: str) -> Optional[str]:
        for dialect, patterns in self.dialect_patterns.items():
            if any(pat in text for pat in patterns):
                return dialect
        return None

    def _detect_voice_type(self, text: str) -> Optional[str]:
        for voice_type, keywords in self.voice_chars.items():
            if any(kw in text for kw in keywords):
                return voice_type
        return None

    def _detect_audio_effects(self, text: str) -> List[str]:
        effects = []
        for category, keywords in self.audio_tags.items():
            if any(kw in text for kw in keywords):
                effects.append(category)
        return effects

    def _generate_tags(self, analysis: Dict) -> List[str]:
        tags = []

        if analysis["basic_emotion"]:
            tags.append(analysis["basic_emotion"])

        if analysis["complex_emotion"]:
            tags.append(analysis["complex_emotion"])

        if analysis["dialect"]:
            tags.append(analysis["dialect"])

        if analysis["voice_type"]:
            tags.append(analysis["voice_type"])

        return tags

    def generate_style_instruction(self, text: str, character_profile: str = "") -> str:
        analysis = self.analyze_text(text)

        instructions = []

        if analysis["basic_emotion"]:
            instructions.append(f"带着{analysis['basic_emotion']}的情绪")

        if analysis["complex_emotion"]:
            instructions.append(f"表现出{analysis['complex_emotion']}")

        if analysis["dialect"]:
            instructions.append(f"用{analysis['dialect']}的方式说话")

        if analysis["voice_type"]:
            instructions.append(f"声音{analysis['voice_type']}")

        if analysis["audio_effects"]:
            instructions.append(f"注意{', '.join(analysis['audio_effects'])}")

        if character_profile:
            instructions.append(f"角色设定：{character_profile}")

        return "，".join(instructions) if instructions else "自然流畅地表达"

    def generate_director_mode(self, text: str, scene: str = "", character: str = "") -> Dict:
        return {
            "role": character or "角色",
            "scene": scene or "普通场景",
            "guidance": self.generate_style_instruction(text, character),
            "raw_text": text
        }


class EmotionAnalyzer:
    def __init__(self):
        self.emotion_keywords = EMOTION_KEYWORDS
        self.complex_patterns = {
            r"(苦笑|强笑|笑着哭)": "带着哽咽的笑意",
            r"(长叹一口气|深深叹气)": "无奈",
            r"(颤抖|发抖)": "紧张/恐惧",
            r"(屏住呼吸|屏息)": "紧张",
            r"(哽咽|抽泣|呜咽)": "悲伤",
        }

    def analyze_dialogue(self, dialogues: List[Dict]) -> List[Dict]:
        analyzed = []
        for dialogue in dialogues:
            result = {
                "character": dialogue.get("character", ""),
                "text": dialogue.get("text", ""),
                "emotions": [],
                "intensity": 0.0,
                "suggested_tags": [],
                "natural_instruction": ""
            }

            text = dialogue.get("text", "")

            for emotion, keywords in self.emotion_keywords.items():
                if any(kw in text for kw in keywords):
                    result["emotions"].append(emotion)
                    result["intensity"] = min(1.0, result["intensity"] + 0.3)

            for pattern, emotion in self.complex_patterns.items():
                if re.search(pattern, text):
                    result["emotions"].append(emotion)
                    result["intensity"] = min(1.0, result["intensity"] + 0.5)

            if result["emotions"]:
                result["suggested_tags"] = [f"({e})" for e in result["emotions"]]
                result["natural_instruction"] = self._generate_natural_instruction(result["emotions"], text)

            analyzed.append(result)

        return analyzed

    def _generate_natural_instruction(self, emotions: List[str], text: str) -> str:
        if not emotions:
            return "自然流畅地表达"

        primary_emotion = emotions[0]
        instructions = []

        emotion_styles = {
            "开心": "语调上扬，带着笑意",
            "悲伤": "声音低沉，带着哽咽感",
            "愤怒": "语气强硬，声音有力",
            "恐惧": "声音颤抖，语速加快",
            "惊讶": "声音提高，语调上扬",
            "温柔": "轻声细语，语调柔和",
            "紧张": "语速加快，偶尔停顿",
            "疲惫": "声音低沉，有气无力",
        }

        if primary_emotion in emotion_styles:
            instructions.append(emotion_styles[primary_emotion])

        if len(emotions) > 1:
            instructions.append(f"同时带着{emotions[1]}的情绪")

        if len(text) > 50:
            instructions.append("句子节奏稍慢，表达细腻")

        return "，".join(instructions) if instructions else "自然表达"


def enhance_text_with_tags(text: str, style: str = "auto") -> str:
    generator = SmartStyleGenerator()
    analysis = generator.analyze_text(text)

    if not analysis["suggested_tags"]:
        return text

    tags_str = "".join([f"({tag})" for tag in analysis["suggested_tags"]])
    return f"{tags_str}{text}"


def batch_analyze_dialogues(dialogues: List[Dict]) -> List[Dict]:
    analyzer = EmotionAnalyzer()
    return analyzer.analyze_dialogue(dialogues)
