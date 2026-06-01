import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class SceneType(Enum):
    NARRATION = "叙述"
    DIALOGUE = "对话"
    ACTION = "动作"
    EMOTIONAL = "情感"
    TRANSITION = "转场"
    FLASHBACK = "回忆"


@dataclass
class Scene:
    type: SceneType
    description: str
    characters: List[str]
    mood: str
    suggested_voice_style: str
    transition_hints: List[str]


@dataclass
class NarrationTemplate:
    template: str
    mood: str
    voice_style: str
    use_cases: List[str]


SCENE_MOOD_TEMPLATES = {
    "黎明": {
        "narration_style": "宁静祥和",
        "voice": "平静/温柔",
        "keywords": ["第一缕阳光", "薄雾", "露珠", "苏醒"]
    },
    "黑夜": {
        "narration_style": "神秘低沉",
        "voice": "低沉/磁性",
        "keywords": ["月光", "星空", "寂静", "阴影"]
    },
    "雨天": {
        "narration_style": "忧郁惆怅",
        "voice": "低沉/感慨",
        "keywords": ["雨滴", "淅淅沥沥", "潮湿", "回忆"]
    },
    "风暴": {
        "narration_style": "紧张激烈",
        "voice": "紧张/急促",
        "keywords": ["狂风", "闪电", "雷鸣", "震撼"]
    },
    "战场": {
        "narration_style": "慷慨激昂",
        "voice": "有力/激昂",
        "keywords": ["刀光剑影", "厮杀", "硝烟", "勇士"]
    },
    "室内": {
        "narration_style": "温馨平和",
        "voice": "温和/亲切",
        "keywords": ["炉火", "灯光", "茶香", "舒适"]
    },
    "森林": {
        "narration_style": "清新自然",
        "voice": "悠远/空灵",
        "keywords": ["鸟鸣", "清风", "绿意", "幽静"]
    },
    "海边": {
        "narration_style": "宽广浪漫",
        "voice": "开阔/舒缓",
        "keywords": ["海浪", "沙滩", "落日", "海风"]
    },
    "城市": {
        "narration_style": "繁华喧嚣",
        "voice": "活力/明快",
        "keywords": ["霓虹", "人群", "车流", "喧嚣"]
    },
    "废墟": {
        "narration_style": "苍凉悲壮",
        "voice": "沉重/感慨",
        "keywords": ["残垣断壁", "荒芜", "萧条", "历史"]
    },
}

TRANSITION_TEMPLATES = [
    ("时间流逝", "光阴似箭，日月如梭，转眼间……", "平静"),
    ("地点转换", "镜头切换到……", "客观"),
    ("情绪高潮", "就在这一刻，一切都改变了……", "紧张"),
    ("回忆插入", "往事如烟，浮现在眼前……", "感慨"),
    ("悬念铺垫", "然而，事情远没有这么简单……", "神秘"),
    ("结局揭示", "故事的真相，终于浮出水面……", "庄严"),
]


class SceneAnalyzer:
    def __init__(self):
        self.scene_templates = SCENE_MOOD_TEMPLATES
        self.transition_templates = TRANSITION_TEMPLATES

    def detect_scene_type(self, text: str) -> SceneType:
        text_lower = text.lower()

        dialogue_indicators = ['"', '"', "说", "道", "问", "答", "喊", "叫"]
        if any(ind in text for ind in dialogue_indicators):
            return SceneType.DIALOGUE

        action_indicators = ["走进", "转身", "拿起", "放下", "看着", "走向", "停下"]
        if any(ind in text for ind in action_indicators):
            return SceneType.ACTION

        emotional_indicators = ["心跳", "感动", "泪水", "悲伤", "喜悦", "激动", "紧张"]
        if any(ind in text for ind in emotional_indicators):
            return SceneType.EMOTIONAL

        flashback_indicators = ["曾经", "那时", "回忆", "想起", "当年", "过去"]
        if any(ind in text for ind in flashback_indicators):
            return SceneType.FLASHBACK

        transition_indicators = ["时间", "地点", "不久", "很快", "一转眼"]
        if any(ind in text for ind in transition_indicators):
            return SceneType.TRANSITION

        return SceneType.NARRATION

    def detect_scene_mood(self, text: str) -> Tuple[str, Dict]:
        for mood, config in self.scene_templates.items():
            if any(kw in text for kw in config["keywords"]):
                return mood, config
        return "普通", {"narration_style": "客观叙述", "voice": "平静", "keywords": []}

    def extract_characters(self, text: str) -> List[str]:
        characters = set()

        name_patterns = [
            r'\*\*([^*]+)\*\*',
            r'【([^】]+)】',
            r'^([^\s:：]+)[:：]',
        ]

        for pattern in name_patterns:
            matches = re.findall(pattern, text)
            characters.update(matches)

        return list(characters)

    def analyze_scene(self, text: str) -> Scene:
        scene_type = self.detect_scene_type(text)
        mood, mood_config = self.detect_scene_mood(text)
        characters = self.extract_characters(text)

        voice_style = self._suggest_voice_style(scene_type, mood)

        return Scene(
            type=scene_type,
            description=self._summarize_scene(text),
            characters=characters,
            mood=mood,
            suggested_voice_style=voice_style,
            transition_hints=self._suggest_transitions(scene_type)
        )

    def _suggest_voice_style(self, scene_type: SceneType, mood: str) -> str:
        base_styles = {
            SceneType.NARRATION: "叙述",
            SceneType.DIALOGUE: "对话",
            SceneType.ACTION: "描述",
            SceneType.EMOTIONAL: "抒情",
            SceneType.TRANSITION: "过渡",
            SceneType.FLASHBACK: "回忆",
        }

        mood_styles = {
            "黎明": "平静/温柔",
            "黑夜": "低沉/神秘",
            "雨天": "忧郁/感慨",
            "风暴": "紧张/急促",
            "战场": "激昂/有力",
            "室内": "温和/亲切",
            "普通": "客观/平和",
        }

        base = base_styles.get(scene_type, "叙述")
        mood_style = mood_styles.get(mood, "平静")

        return f"{base}，{mood_style}"

    def _suggest_transitions(self, scene_type: SceneType) -> List[str]:
        if scene_type == SceneType.TRANSITION:
            return [t[1] for t in self.transition_templates]
        return []

    def _summarize_scene(self, text: str) -> str:
        if len(text) <= 100:
            return text
        return text[:100] + "..."


class NarratorGenerator:
    def __init__(self):
        self.scene_analyzer = SceneAnalyzer()
        self.transition_templates = TRANSITION_TEMPLATES

    def generate_scene_narration(
        self,
        scene: Scene,
        previous_scene: Optional[Scene] = None
    ) -> str:
        if scene.type == SceneType.DIALOGUE:
            return self._generate_dialogue_intro(scene)
        elif scene.type == SceneType.ACTION:
            return self._generate_action_narration(scene)
        elif scene.type == SceneType.EMOTIONAL:
            return self._generate_emotional_narration(scene)
        elif scene.type == SceneType.TRANSITION:
            return self._generate_transition(scene, previous_scene)
        elif scene.type == SceneType.FLASHBACK:
            return self._generate_flashback_intro(scene)
        else:
            return self._generate_basic_narration(scene)

    def _generate_dialogue_intro(self, scene: Scene) -> str:
        templates = [
            "此刻，{characters}之间的对话正在进行。",
            "画面中，{characters}开口了。",
            "气氛微妙，{characters}开始交谈。",
        ]

        template = templates[len(scene.characters) % len(templates)]
        chars = "、".join(scene.characters[:3]) if scene.characters else "众人"
        return template.format(characters=chars)

    def _generate_action_narration(self, scene: Scene) -> str:
        return f"镜头捕捉到关键的动作瞬间，{scene.description}"

    def _generate_emotional_narration(self, scene: Scene) -> str:
        mood_descriptions = {
            "黎明": "晨曦初现，希望在心中萌芽。",
            "黑夜": "夜色深沉，思绪万千。",
            "雨天": "雨声淅沥，触动心弦。",
            "风暴": "风云突变，情绪翻涌。",
            "普通": "情感涌动，难以平静。",
        }
        return mood_descriptions.get(scene.mood, "情感在此刻达到高潮。")

    def _generate_transition(self, scene: Scene, previous: Optional[Scene]) -> str:
        for name, template, _ in self.transition_templates:
            if name in scene.description:
                return template

        return "画面切换，时空流转……"

    def _generate_flashback_intro(self, scene: Scene) -> str:
        templates = [
            "记忆如潮水般涌来，那是多年前的往事……",
            "时光倒流，让我们回到从前……",
            "往事浮现在眼前，那是一段尘封的回忆……",
        ]
        return templates[len(scene.characters) % len(templates)]

    def _generate_basic_narration(self, scene: Scene) -> str:
        return f"场景展开：{scene.description}"

    def generate_narration_for_book(
        self,
        text: str,
        insert_narrations: bool = True,
        style: str = "auto"
    ) -> str:
        paragraphs = text.split("\n\n")
        result = []

        for i, para in enumerate(paragraphs):
            para = para.strip()
            if not para:
                continue

            if insert_narrations:
                scene = self.scene_analyzer.analyze_scene(para)

                if scene.type != SceneType.DIALOGUE and len(para) > 50:
                    narration = self.generate_scene_narration(scene)
                    if style == "director":
                        result.append(f"【导演提示】{narration}")
                    elif style == "simple":
                        result.append(narration)

            result.append(para)

        return "\n\n".join(result)


class BookEnhancer:
    def __init__(self):
        self.scene_analyzer = SceneAnalyzer()
        self.narrator = NarratorGenerator()
        self.smart_tags = None

    def enhance_book(
        self,
        text: str,
        add_scene_notes: bool = True,
        add_emotion_tags: bool = True,
        polish_text: bool = True
    ) -> Dict:
        result = {
            "original": text,
            "enhanced": text,
            "scenes": [],
            "suggestions": []
        }

        if add_scene_notes:
            result["enhanced"] = self.narrator.generate_narration_for_book(
                result["enhanced"],
                insert_narrations=True,
                style="simple"
            )

        paragraphs = text.split("\n\n")
        for para in paragraphs:
            if para.strip():
                scene = self.scene_analyzer.analyze_scene(para)
                result["scenes"].append({
                    "type": scene.type.value,
                    "mood": scene.mood,
                    "voice_style": scene.suggested_voice_style,
                    "characters": scene.characters
                })

        return result

    def get_voice_guidance(self, text: str) -> List[Dict]:
        scenes = self.scene_analyzer.analyze_scene(text)

        return [{
            "scene_type": scenes.type.value,
            "mood": scenes.mood,
            "voice_style": scenes.suggested_voice_style,
            "characters": scenes.characters,
            "guidance": self.narrator.generate_scene_narration(scenes)
        }]


def auto_generate_narrations(text: str, style: str = "simple") -> str:
    enhancer = BookEnhancer()
    result = enhancer.enhance_book(text, add_scene_notes=True)
    return result["enhanced"]


def analyze_book_scenes(text: str) -> List[Dict]:
    enhancer = BookEnhancer()
    return enhancer.enhance_book(text)["scenes"]
