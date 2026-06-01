import os
import subprocess
from pathlib import Path
from typing import List, Optional, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
from loguru import logger
import numpy as np


class AudioConverter:
    SUPPORTED_FORMATS = ["wav", "mp3", "m4b", "flac", "aac", "ogg", "opus"]

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path
        self._check_ffmpeg()

    def _check_ffmpeg(self):
        try:
            subprocess.run([self.ffmpeg_path, "-version"], capture_output=True, check=True)
            logger.info("FFmpeg已就绪")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("FFmpeg未安装，音频格式转换功能将受限")
            self.ffmpeg_path = None

    def convert(
        self,
        input_path: str,
        output_path: str,
        bitrate: str = "128k",
        sample_rate: Optional[int] = None,
        channels: int = 1
    ) -> bool:
        if not self.ffmpeg_path:
            logger.error("FFmpeg不可用，无法转换格式")
            return False

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-vn",
            "-acodec", self._get_codec(output_path.suffix),
            "-ab", bitrate,
            "-ar", str(sample_rate) if sample_rate else "24000",
            "-ac", str(channels)
        ]

        if output_path.suffix.lower() == ".m4b":
            cmd.extend(["-c:a", "aac"])

        cmd.append(str(output_path))

        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"转换失败: {result.stderr}")
                return False
            logger.info(f"已转换: {output_path}")
            return True
        except Exception as e:
            logger.error(f"转换异常: {e}")
            return False

    def _get_codec(self, extension: str) -> str:
        codec_map = {
            ".mp3": "libmp3lame",
            ".aac": "aac",
            ".m4b": "aac",
            ".ogg": "libvorbis",
            ".opus": "libopus",
            ".flac": "flac",
            ".wav": "pcm_s16le"
        }
        return codec_map.get(extension.lower(), "copy")

    def merge_audio_files(
        self,
        input_files: List[str],
        output_path: str,
        temp_dir: str = "temp_merge"
    ) -> bool:
        if not self.ffmpeg_path:
            logger.error("FFmpeg不可用，无法合并音频")
            return False

        temp_dir = Path(temp_dir)
        temp_dir.mkdir(parents=True, exist_ok=True)

        concat_file = temp_dir / "concat_list.txt"
        with open(concat_file, "w", encoding="utf-8") as f:
            for file_path in input_files:
                f.write(f"file '{os.path.abspath(file_path)}'\n")

        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            output_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"合并失败: {result.stderr}")
                return False
            logger.info(f"音频已合并: {output_path}")
            return True
        except Exception as e:
            logger.error(f"合并异常: {e}")
            return False


class MetadataEmbedder:
    @staticmethod
    def embed_metadata(
        audio_path: str,
        title: str,
        author: str = "",
        album: str = "",
        cover_path: Optional[str] = None,
        chapter_file: Optional[str] = None
    ) -> bool:
        try:
            import mutagen
            from mutagen.mp4 import MP4
            from mutagen.flac import FLAC
            from mutagen.mp3 import MP3
            from mutagen.easyid3 import EasyID3

            ext = Path(audio_path).suffix.lower()

            if ext in [".m4b", ".m4a"]:
                audio = MP4(audio_path)
                audio["\xa9nam"] = title
                if author:
                    audio["\xa9ART"] = author
                if album:
                    audio["\xa9alb"] = album
                if cover_path:
                    from mutagen.mp4 import MP4Cover
                    with open(cover_path, "rb") as f:
                        audio["covr"] = [MP4Cover(f.read(), imageformat=3)]
                audio.save()

            elif ext == ".mp3":
                audio = MP3(audio_path, ID3=EasyID3)
                audio["title"] = title
                if author:
                    audio["artist"] = author
                if album:
                    audio["album"] = album
                audio.save()

            elif ext == ".flac":
                audio = FLAC(audio_path)
                audio["title"] = title
                if author:
                    audio["artist"] = author
                if album:
                    audio["album"] = album
                audio.save()

            logger.info(f"元数据已嵌入: {audio_path}")
            return True

        except ImportError:
            logger.warning("mutagen未安装，元数据嵌入功能不可用")
            return False
        except Exception as e:
            logger.error(f"元数据嵌入失败: {e}")
            return False


class ConcurrentProcessor:
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers

    def process_batch(
        self,
        items: List[Dict],
        process_func,
        desc: str = "处理中"
    ) -> List:
        results = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(process_func, item): i for i, item in enumerate(items)}
            for future in as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"处理失败: {e}")
                    results.append(None)

        return results


class AudioNormalizer:
    @staticmethod
    def normalize_loudness(
        input_path: str,
        output_path: str,
        target_lufs: float = -16.0
    ) -> bool:
        try:
            import pyloudnorm as pyln

            import soundfile as sf
            data, sr = sf.read(input_path)

            meter = pyln.Meter(sr)
            loudness = meter.integrated_loudness(data)

            loudness_normalizer = pyln.Normalizer(target_loudness=target_lufs)
            normalized_data = loudness_normalizer.normalize(data)

            sf.write(output_path, normalized_data, sr)
            logger.info(f"响度已标准化: {output_path}")
            return True

        except ImportError:
            logger.warning("pyloudnorm未安装，跳过响度标准化")
            return False
        except Exception as e:
            logger.error(f"响度标准化失败: {e}")
            return False

    @staticmethod
    def apply_fade(
        input_path: str,
        output_path: str,
        fade_in: float = 0.5,
        fade_out: float = 1.0
    ) -> bool:
        try:
            import soundfile as sf
            import numpy as np

            data, sr = sf.read(input_path)

            fade_in_samples = int(fade_in * sr)
            fade_out_samples = int(fade_out * sr)

            if fade_in_samples > 0:
                fade_in_curve = np.linspace(0, 1, fade_in_samples)
                data[:fade_in_samples] *= fade_in_curve[:, np.newaxis] if len(data.shape) > 1 else fade_in_curve

            if fade_out_samples > 0:
                fade_out_curve = np.linspace(1, 0, fade_out_samples)
                if len(data.shape) > 1:
                    data[-fade_out_samples:] *= fade_out_curve[:, np.newaxis]
                else:
                    data[-fade_out_samples:] *= fade_out_curve

            sf.write(output_path, data, sr)
            return True

        except Exception as e:
            logger.error(f"淡入淡出应用失败: {e}")
            return False
