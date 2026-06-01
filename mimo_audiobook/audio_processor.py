import os
import numpy as np
import soundfile as sf
from typing import List, Optional
from loguru import logger


class AudioProcessor:
    def __init__(self, sample_rate: int = 24000):
        self.sample_rate = sample_rate

    def bytes_to_numpy(self, audio_bytes: bytes) -> np.ndarray:
        audio_int16 = np.frombuffer(audio_bytes, dtype=np.int16)
        return audio_int16.astype(np.float32) / 32768.0

    def numpy_to_bytes(self, audio_data: np.ndarray) -> bytes:
        audio_int16 = (audio_data * 32768.0).astype(np.int16)
        return audio_int16.tobytes()

    def concatenate(
        self,
        audio_list: List[np.ndarray],
        pause_between: float = 0.3
    ) -> np.ndarray:
        if not audio_list:
            return np.array([])

        result = audio_list[0].copy()
        pause_samples = int(pause_between * self.sample_rate)

        for audio in audio_list[1:]:
            result = np.concatenate([
                result,
                np.zeros(pause_samples, dtype=np.float32),
                audio
            ])

        return result

    def add_silence(
        self,
        audio_data: np.ndarray,
        before: float = 0.0,
        after: float = 0.0
    ) -> np.ndarray:
        parts = []
        if before > 0:
            parts.append(np.zeros(int(before * self.sample_rate), dtype=np.float32))
        parts.append(audio_data)
        if after > 0:
            parts.append(np.zeros(int(after * self.sample_rate), dtype=np.float32))
        return np.concatenate(parts)

    def normalize(self, audio_data: np.ndarray, target_db: float = -3.0) -> np.ndarray:
        peak = np.max(np.abs(audio_data))
        if peak == 0:
            return audio_data
        target_peak = 10 ** (target_db / 20.0)
        gain = target_peak / peak
        return audio_data * gain

    def trim_silence(
        self,
        audio_data: np.ndarray,
        threshold: float = 0.01,
        min_silence: float = 0.1
    ) -> np.ndarray:
        abs_audio = np.abs(audio_data)
        above_threshold = abs_audio > threshold

        start_idx = 0
        for i, val in enumerate(above_threshold):
            if val:
                start_idx = i
                break

        end_idx = len(audio_data)
        for i in range(len(above_threshold) - 1, -1, -1):
            if above_threshold[i]:
                end_idx = i + 1
                break

        return audio_data[start_idx:end_idx]

    def fade_in_out(
        self,
        audio_data: np.ndarray,
        fade_in: float = 0.1,
        fade_out: float = 0.1
    ) -> np.ndarray:
        result = audio_data.copy()
        fade_in_samples = int(fade_in * self.sample_rate)
        fade_out_samples = int(fade_out * self.sample_rate)

        if fade_in_samples > 0 and len(result) > fade_in_samples:
            fade_window = np.linspace(0, 1, fade_in_samples)
            result[:fade_in_samples] *= fade_window

        if fade_out_samples > 0 and len(result) > fade_out_samples:
            fade_window = np.linspace(1, 0, fade_out_samples)
            result[-fade_out_samples:] *= fade_window

        return result

    def load_audio(self, file_path: str) -> np.ndarray:
        data, sr = sf.read(file_path)
        if sr != self.sample_rate:
            logger.warning(f"采样率不匹配: {sr} != {self.sample_rate}")
        if len(data.shape) > 1:
            data = data.mean(axis=1)
        return data

    def save_audio(
        self,
        audio_data: np.ndarray,
        file_path: str,
        format: str = "wav"
    ):
        os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
        sf.write(file_path, audio_data, self.sample_rate, format=format)
        logger.info(f"音频已保存: {file_path}")

    def apply_filters(
        self,
        audio_data: np.ndarray,
        normalize: bool = True,
        trim_silence: bool = True,
        fade: bool = True
    ) -> np.ndarray:
        result = audio_data.copy()
        if trim_silence:
            result = self.trim_silence(result)
        if normalize:
            result = self.normalize(result)
        if fade:
            result = self.fade_in_out(result)
        return result
