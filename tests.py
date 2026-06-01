import os
import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


class TestTypes:
    def test_character_creation(self):
        from mimo_audiobook.types import Character, CharacterType
        char = Character(
            name="测试角色",
            type=CharacterType.PRESET,
            voice="冰糖"
        )
        assert char.name == "测试角色"
        assert char.type == CharacterType.PRESET
        assert char.enabled is True


class TestAudioProcessor:
    @pytest.fixture
    def processor(self):
        from mimo_audiobook.audio_processor import AudioProcessor
        return AudioProcessor(sample_rate=24000)

    def test_conversion(self, processor):
        import numpy as np
        test_data = np.random.randn(1000).astype(np.float32) * 0.5
        bytes_data = processor.numpy_to_bytes(test_data)
        recovered = processor.bytes_to_numpy(bytes_data)
        assert len(recovered) == len(test_data)

    def test_concatenate(self, processor):
        import numpy as np
        audio1 = np.ones(1000, dtype=np.float32) * 0.5
        audio2 = np.ones(1000, dtype=np.float32) * 0.3
        result = processor.concatenate([audio1, audio2])
        assert len(result) > len(audio1) + len(audio2)


class TestDialogueParser:
    @pytest.fixture
    def characters(self):
        from mimo_audiobook.types import Character, CharacterType
        return [
            Character(name="旁白", type=CharacterType.PRESET, voice="冰糖"),
            Character(name="小明", type=CharacterType.PRESET, voice="苏打"),
        ]

    def test_extract_dialogue(self, characters):
        from mimo_audiobook.book_parser import DialogueParser
        text = """**旁白**: 清晨的阳光。
**小明**: "你好！"
普通文本。
"""
        dialogues = DialogueParser.extract_dialogue(text, characters)
        assert len(dialogues) >= 3

    def test_split_long_text(self):
        from mimo_audiobook.book_parser import DialogueParser
        long_text = "句子一。句子二。句子三。句子四。" * 20
        chunks = DialogueParser.split_long_text(long_text, max_length=50)
        assert len(chunks) > 1


class TestProjectManager:
    @pytest.fixture
    def temp_dir(self, tmp_path):
        return tmp_path

    def test_state_management(self, temp_dir):
        from mimo_audiobook.project_manager import ProjectManager
        pm = ProjectManager(str(temp_dir))
        pm.state.book_path = "test.txt"
        pm.save_state()

        pm2 = ProjectManager(str(temp_dir))
        assert pm2.state.book_path == "test.txt"


def run_tests():
    pytest.main([__file__, "-v"])


if __name__ == "__main__":
    run_tests()
