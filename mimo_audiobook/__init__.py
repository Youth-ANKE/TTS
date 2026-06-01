from .types import (
    VoiceModel,
    CharacterType,
    PresetVoice,
    Character,
    DialogueLine,
    AudioSegment,
    Chapter,
    AudioBookConfig,
    ProjectState,
)
from .tts_client import MiMoTTSClient, get_preset_voices
from .book_parser import EBookParser, DialogueParser
from .audio_processor import AudioProcessor
from .project_manager import ProjectManager, VOICE_DESIGN_TEMPLATES
from .generator import AudioBookGenerator
from .ebook_converter import EbookConverter, CoverExtractor, get_cover_from_ebook
from .audio_utils import AudioConverter, MetadataEmbedder, ConcurrentProcessor, AudioNormalizer
from .smart_tags import SmartStyleGenerator, EmotionAnalyzer, enhance_text_with_tags, batch_analyze_dialogues
from .voice_adapter import (
    CharacterVoiceAdapter,
    TextPolisher,
    VoiceRhythmOptimizer,
    CharacterProfile,
    create_character_profile,
    polish_text_for_tts
)
from .scene_processor import (
    SceneAnalyzer,
    NarratorGenerator,
    BookEnhancer,
    auto_generate_narrations,
    analyze_book_scenes
)
from .batch_processor import (
    BatchProcessor,
    MultiBookProcessor,
    PipelineBuilder,
    ProjectManager as BatchProjectManager,
    create_pipeline
)

__all__ = [
    "VoiceModel",
    "CharacterType",
    "PresetVoice",
    "Character",
    "DialogueLine",
    "AudioSegment",
    "Chapter",
    "AudioBookConfig",
    "ProjectState",
    "MiMoTTSClient",
    "get_preset_voices",
    "EBookParser",
    "DialogueParser",
    "AudioProcessor",
    "ProjectManager",
    "VOICE_DESIGN_TEMPLATES",
    "AudioBookGenerator",
    "EbookConverter",
    "CoverExtractor",
    "get_cover_from_ebook",
    "AudioConverter",
    "MetadataEmbedder",
    "ConcurrentProcessor",
    "AudioNormalizer",
    "SmartStyleGenerator",
    "EmotionAnalyzer",
    "enhance_text_with_tags",
    "batch_analyze_dialogues",
    "CharacterVoiceAdapter",
    "TextPolisher",
    "VoiceRhythmOptimizer",
    "CharacterProfile",
    "create_character_profile",
    "polish_text_for_tts",
    "SceneAnalyzer",
    "NarratorGenerator",
    "BookEnhancer",
    "auto_generate_narrations",
    "analyze_book_scenes",
    "BatchProcessor",
    "MultiBookProcessor",
    "PipelineBuilder",
    "BatchProjectManager",
    "create_pipeline",
]

__version__ = "2.1.0"
