import gradio as gr
import os
import sys
from pathlib import Path
from loguru import logger
from typing import Optional

from .generator import AudioBookGenerator
from .types import Character, CharacterType
from .tts_client import get_preset_voices
from .project_manager import VOICE_DESIGN_TEMPLATES
from .smart_tags import SmartStyleGenerator, EmotionAnalyzer
from .voice_adapter import TextPolisher, CharacterVoiceAdapter
from .scene_processor import SceneAnalyzer, NarratorGenerator


class EnhancedWebUI:
    def __init__(self):
        self.generator: Optional[AudioBookGenerator] = None
        self.style_gen = SmartStyleGenerator()
        self.emotion_analyzer = EmotionAnalyzer()
        self.text_polisher = TextPolisher()
        self.scene_analyzer = SceneAnalyzer()
        self.narrator_gen = NarratorGenerator()
        self.voice_adapter = CharacterVoiceAdapter()

    def initialize_generator(self, api_key: str, project_dir: str = ".") -> str:
        try:
            self.generator = AudioBookGenerator(project_dir)
            self.generator.init_tts_client(api_key)
            return "✅ 初始化成功！"
        except Exception as e:
            return f"❌ 初始化失败: {e}"

    def analyze_text_smart(self, text: str) -> tuple:
        analysis = self.style_gen.analyze_text(text)
        return (
            "\n".join([
                f"🎭 基础情绪: {analysis['basic_emotion']}",
                f"💭 复杂情绪: {analysis['complex_emotion']}",
                f"🌍 方言: {analysis['dialect']}",
                f"🎤 音色类型: {analysis['voice_type']}",
                f"🎶 音效: {', '.join(analysis['audio_effects'])}",
                "",
                f"🎯 推荐标签: {' '.join([f'({t})' for t in analysis['suggested_tags']])}"
            ]),
            self.style_gen.generate_style_instruction(text),
            "\n".join([f"({t})" for t in analysis['suggested_tags']]) + text
        )

    def polish_text(self, text: str) -> str:
        return self.text_polisher.polish_for_tts(text, add_pauses=True)

    def generate_narration(self, text: str) -> tuple:
        scene = self.scene_analyzer.analyze_scene(text)
        narration = self.narrator_gen.generate_scene_narration(scene)
        return (
            scene.type.value,
            scene.mood,
            ', '.join(scene.characters),
            scene.suggested_voice_style,
            narration
        )

    def preview_character(self, char_name: str, text: str) -> tuple:
        if not self.generator:
            return "❌ 请先初始化", None
        try:
            output_path = self.generator.preview_character(char_name, text)
            return f"✅ 预览成功", output_path
        except Exception as e:
            return f"❌ 预览失败: {e}", None

    def refresh_characters(self):
        if not self.generator:
            return []
        chars = self.generator.list_characters()
        return [[
            c.name,
            c.type.value if hasattr(c.type, 'value') else str(c.type),
            c.voice or c.description[:30] + "..." if c.description else "无",
            c.style_instructions or "无",
            "启用" if c.enabled else "禁用"
        ] for c in chars]

    def add_preset_character(self, name: str, voice: str, style: str) -> str:
        if not self.generator:
            return "❌ 请先初始化"
        if not name:
            return "⚠️ 请输入角色名称"
        char = Character(
            name=name,
            type=CharacterType.PRESET,
            voice=voice,
            style_instructions=style
        )
        if self.generator.add_character(char):
            return f"✅ 角色 '{name}' 添加成功"
        return f"⚠️ 角色 '{name}' 已存在"

    def add_design_character(self, name: str, template: str, desc: str, style: str) -> str:
        if not self.generator:
            return "❌ 请先初始化"
        if not name:
            return "⚠️ 请输入角色名称"

        if template in VOICE_DESIGN_TEMPLATES:
            description = VOICE_DESIGN_TEMPLATES[template]
        else:
            description = desc

        if not description:
            return "⚠️ 请选择模板或输入描述"

        char = Character(
            name=name,
            type=CharacterType.VOICE_DESIGN,
            description=description,
            style_instructions=style
        )
        if self.generator.add_character(char):
            return f"✅ 角色 '{name}' 添加成功"
        return f"⚠️ 角色 '{name}' 已存在"


def create_web_ui():
    ui = EnhancedWebUI()
    preset_voices = get_preset_voices()
    voice_options = list(preset_voices.keys())
    template_options = list(VOICE_DESIGN_TEMPLATES.keys())

    custom_css = """
    .gradio-container { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    .app-header { padding: 20px; background: white; border-radius: 10px; margin-bottom: 20px; }
    .tab-content { padding: 20px; background: white; border-radius: 10px; }
    """

    with gr.Blocks(
        title="MiMo有声书生成器", 
        theme=gr.themes.Soft(), 
        css=custom_css
    ) as app:
        with gr.Row():
            gr.Markdown("""
            # 🎧 MiMo有声书生成器 v2.1
            **基于小米MiMo语音合成API的专业多人有声书制作工具
            """)

        with gr.Tabs():
            with gr.TabItem("⚙️ 设置", id="settings_tab"):
                with gr.Row():
                    with gr.Column(scale=2):
                        api_key_input = gr.Textbox(
                            label="MiMo API密钥",
                            type="password",
                            placeholder="输入你的API密钥",
                            value=os.environ.get("MIMO_API_KEY", "")
                        )
                        project_dir_input = gr.Textbox(
                            label="项目目录",
                            value="."
                        )
                    with gr.Column(scale=1):
                        init_btn = gr.Button("初始化", variant="primary", size="lg")
                        init_status = gr.Textbox(
                            label="初始化状态",
                            interactive=False
                        )

                with gr.Row():
                    with gr.Column():
                        gr.Markdown("""
                        ### 📚 支持的输入格式
                        - 纯文本 (.txt)
                        - EPUB电子书 (.epub)
                        - PDF文档 (.pdf)
                        - Word文档 (.docx)
                        - MOBI/Kindle电子书 (.mobi/.azw3)
                        - FictionBook (.fb2)
                        """)

                init_btn.click(
                    fn=ui.initialize_generator,
                    inputs=[api_key_input, project_dir_input],
                    outputs=[init_status]
                )

            with gr.TabItem("📖 生成有声书"):
                with gr.Row():
                    with gr.Column(scale=3):
                        book_upload = gr.File(
                            label="📖 选择电子书文件",
                            file_count="single",
                            file_types=[".txt", ".epub", ".pdf", ".docx", ".mobi", ".azw3", ".fb2"]
                        )
                        book_text_preview = gr.Textbox(
                            label="📝 文本预览",
                            lines=10,
                            placeholder="预览书籍内容..."
                        )

                        with gr.Row():
                            enable_smart_tags = gr.Checkbox(
                                True,
                                label="启用智能标签",
                                value=True
                            )
                            auto_narrations = gr.Checkbox(
                                True,
                                label="自动生成场景旁白",
                                value=True
                            )

                        with gr.Accordion("⚙️ 生成设置", open=True):
                            output_format_select = gr.Radio(
                                ["wav", "mp3", "m4b", "flac"],
                                value="wav",
                                label="输出格式"
                            )
                            combine_check = gr.Checkbox(
                                True,
                                label="合并所有章节"
                            )
                            resume_check = gr.Checkbox(
                                True,
                                label="恢复上次进度"
                            )
                            sample_rate_select = gr.Radio(
                                [16000, 24000, 44100],
                                value=24000,
                                label="采样率"
                            )

                    with gr.Column(scale=2):
                        progress_log = gr.Textbox(
                            label="📊 进度日志",
                            lines=12,
                            interactive=False
                        )
                        progress_bar = gr.Progress()
                        generate_btn = gr.Button(
                            "🚀 开始生成", variant="primary", size="lg")
                        output_list = gr.FileExplorer(
                            label="📁 输出文件",
                            glob="*.wav"
                        )

                def on_book_upload(book_file):
                    if book_file:
                        try:
                            import os
                            with open(book_file.name, "r", encoding="utf-8", errors="ignore") as f:
                                content = f.read(5000)
                            return content
                        except Exception as e:
                            return f"无法读取文件: {e}"
                    return ""

                book_upload.change(
                    fn=on_book_upload,
                    inputs=[book_upload],
                    outputs=[book_text_preview]
                )

            with gr.TabItem("🎭 角色管理"):
                with gr.Row():
                    with gr.Column(scale=2):
                        with gr.Row():
                            gr.Markdown("""
                            ### 角色列表
                            """)
                        refresh_characters_btn = gr.Button("🔄 刷新列表")
                        with gr.Row():
                            character_table = gr.DataFrame(
                                headers=["名称", "类型", "音色/描述", "风格", "状态"],
                                datatype=["str", "str", "str", "str", "str"],
                                label="已配置角色",
                                interactive=False
                            )

                with gr.Accordion("➕ 添加预置音色角色", open=False):
                    preset_char_name = gr.Textbox(
                        label="角色名称",
                        placeholder="如：旁白、小明"
                    )
                    preset_char_voice = gr.Dropdown(
                        voice_options,
                        value=voice_options[0],
                        label="选择预置音色"
                    )
                    preset_char_style = gr.Textbox(
                        label="风格指令",
                        placeholder="如：叙述语调，平稳自然"
                    )
                    add_preset_btn = gr.Button("添加预置音色角色")

                with gr.Accordion("➕ 添加文本设计音色角色", open=False):
                    design_char_name = gr.Textbox(
                        label="角色名称",
                        placeholder="如：小精灵"
                    )
                    design_template = gr.Dropdown(
                        template_options,
                        label="选择音色模板",
                        value=""
                    )
                    design_desc = gr.Textbox(
                        label="自定义描述",
                        placeholder="输入自定义音色描述..."
                    )
                    design_style = gr.Textbox(
                        label="风格指令"
                    )
                    add_design_btn = gr.Button("添加设计音色角色")

                with gr.Accordion("🎤 预览角色音色", open=False):
                    preview_char_select = gr.Dropdown(
                        label="选择角色"
                    )
                    preview_text_input = gr.Textbox(
                        label="测试文本",
                        value="这是一段测试文本，用于试听音色效果。"
                    )
                    preview_result = gr.Textbox(
                        label="预览结果",
                        interactive=False
                    )
                    preview_audio = gr.Audio(
                        label="预览音频",
                        interactive=False
                    )
                    preview_btn = gr.Button("预览音色")

                refresh_characters_btn.click(
                    fn=ui.refresh_characters,
                    outputs=[character_table]
                )
                add_preset_btn.click(
                    fn=ui.add_preset_character,
                    inputs=[preset_char_name, preset_char_voice, preset_char_style],
                    outputs=[progress_log]
                )
                add_design_btn.click(
                    fn=ui.add_design_character,
                    inputs=[design_char_name, design_template, design_desc, design_style],
                    outputs=[progress_log]
                )
                preview_btn.click(
                    fn=ui.preview_character,
                    inputs=[preview_char_select, preview_text_input],
                    outputs=[preview_result, preview_audio]
                )

            with gr.TabItem("✨ 智能工具"):
                with gr.Row():
                    with gr.Column(scale=2):
                        smart_input_text = gr.Textbox(
                            label="📝 输入文本",
                            lines=5,
                            placeholder="输入一段文本来分析..."
                        )
                        with gr.Row():
                            analyze_btn = gr.Button("🔍 分析文本")
                            polish_btn = gr.Button("📝 润色文本")
                            narrate_btn = gr.Button("🎙️ 生成旁白")

                    with gr.Column(scale=3):
                        smart_analysis_output = gr.Textbox(
                            label="🎯 分析结果",
                            lines=8
                        )
                        smart_instruction_output = gr.Textbox(
                            label="📝 风格指令"
                        )
                        smart_tags_output = gr.Textbox(
                            label="🏷️ 带标签文本"
                        )
                        with gr.Row():
                            scene_type_output = gr.Textbox(label="场景类型")
                            scene_mood_output = gr.Textbox(label="氛围")
                            scene_characters_output = gr.Textbox(label="角色")
                            scene_voice_output = gr.Textbox(label="推荐音色")
                        scene_narration_output = gr.Textbox(
                            label="🎭 生成的旁白",
                            lines=3
                        )

                analyze_btn.click(
                    fn=ui.analyze_text_smart,
                    inputs=[smart_input_text],
                    outputs=[smart_analysis_output, smart_instruction_output, smart_tags_output]
                )
                polish_btn.click(
                    fn=ui.polish_text,
                    inputs=[smart_input_text],
                    outputs=[smart_tags_output]
                )
                narrate_btn.click(
                    fn=ui.generate_narration,
                    inputs=[smart_input_text],
                    outputs=[scene_type_output, scene_mood_output, scene_characters_output, scene_voice_output, scene_narration_output]
                )

            with gr.TabItem("📚 教程"):
                gr.Markdown("""
                # 📖 使用教程

                ## 快速开始
                1. 在「设置」标签页输入API密钥并初始化
                2. 在「生成有声书」上传书籍并配置选项
                3. 在「角色管理」配置角色音色
                4. 点击「开始生成」

                ## 对话格式示例

                ### 支持的对话格式

                **Markdown格式（推荐）:
                ```markdown
                **旁白**: 清晨的阳光洒进房间。
                **小明**: "你好！"
                **小红**: '你好！'
                ```

                ### 场景氛围模板

                - 黎明、黑夜、雨天、风暴、战场、室内、森林、海边、城市、废墟

                ### 音色设计模板

                - 老爷爷、老奶奶、小男孩、小女孩、御姐、正太、新闻主播、评书先生、深夜电台、古装美人

                ### 输出格式

                - WAV: 无损高质量
                - MP3: 常用格式
                - M4B: 有声书专用格式
                - FLAC: 无损压缩

                ## 快捷命令

                ### 命令行使用
                ```bash
                python mimo.py init --api-key your-key
                python mimo.py generate book.txt
                python mimo.py character add-preset "旁白" 冰糖
                python mimo.py character preview "旁白"
                ```
                """)

    return app


def launch_web_ui(server_name: str = "0.0.0.0", server_port: int = 7860):
    app = create_web_ui()
    logger.info(f"🚀 启动Web界面: http://{server_name}:{server_port}")
    app.launch(server_name=server_name, server_port=server_port, share=False, inbrowser=True)


if __name__ == "__main__":
    launch_web_ui()
