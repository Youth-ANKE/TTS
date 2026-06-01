#!/usr/bin/env python3
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from mimo_audiobook.generator import AudioBookGenerator
from mimo_audiobook.web_ui import launch_web_ui


def main():
    project_dir = os.environ.get('PROJECT_DIR', '.')
    host = os.environ.get('WEB_HOST', '0.0.0.0')
    port = int(os.environ.get('WEB_PORT', '7860'))

    generator = AudioBookGenerator(project_dir)

    api_key = os.environ.get('MIMO_API_KEY')
    if api_key:
        generator.init_tts_client(api_key)
        print(f"✅ API密钥已配置")
    else:
        print("⚠️  未设置MIMO_API_KEY，请在Web界面中配置")

    print(f"\n🚀 正在启动Web界面...")
    print(f"   地址: http://{host}:{port}")
    print(f"   项目目录: {project_dir}\n")

    launch_web_ui(generator, server_name=host, server_port=port)


if __name__ == "__main__":
    main()
