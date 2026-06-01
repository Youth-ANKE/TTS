import os
import sys
from pathlib import Path
import click
from dotenv import load_dotenv
from loguru import logger

from .types import Character, CharacterType, AudioBookConfig
from .generator import AudioBookGenerator
from .project_manager import VOICE_DESIGN_TEMPLATES, ProjectManager
from .tts_client import get_preset_voices

load_dotenv()
logger.remove()
logger.add(sys.stderr, level="INFO")


@click.group()
@click.option('--debug', is_flag=True, help='启用调试日志')
@click.option('--config', help='配置文件路径')
@click.version_option(version="2.1.0")
def cli(debug, config):
    """
    🎧 MiMo有声书生成器 - 基于小米MiMo语音合成API的专业多人有声书制作工具

    功能特性：
    * 支持多种电子书格式 (TXT/EPUB/PDF/DOCX/MOBI/AZW3/FB2)
    * 三种音色模式 (预置/文本设计/音色克隆)
    * 智能情绪分析和风格标签生成
    * 场景感知旁白自动生成
    * Web图形界面和命令行界面
    * 进度保存和断点续传
    """
    if debug:
        logger.remove()
        logger.add(sys.stderr, level="DEBUG")
        click.echo("🔧 调试模式已启用")


@cli.command()
@click.option('--api-key', help='MiMo API密钥')
@click.option('--project-dir', default='.', help='项目目录')
@click.option('--overwrite', is_flag=True, help='覆盖现有配置')
def init(api_key, project_dir, overwrite):
    """
    🔧 初始化项目配置

    设置API密钥和项目配置，保存到配置文件。
    如果不提供API密钥，将从环境变量MIMO_API_KEY读取。
    """
    if not api_key:
        api_key = os.environ.get("MIMO_API_KEY")

    if not api_key:
        click.echo("❌ 请提供API密钥或设置MIMO_API_KEY环境变量")
        click.echo("使用 --api-key 参数或设置环境变量")
        return

    generator = AudioBookGenerator(project_dir)
    generator.init_tts_client(api_key)

    config_file = Path(project_dir) / "config.json"
    if config_file.exists() and not overwrite:
        click.echo(f"⚠️  配置文件已存在，使用 --overwrite 覆盖")
    else:
        click.echo(f"✅ 项目已初始化: {project_dir}")
        click.echo(f"   配置已保存")


@cli.command()
@click.option('--api-key', help='MiMo API密钥 (如未设置)')
@click.option('--project-dir', default='.', help='项目目录')
@click.argument('book_path')
@click.argument('output_path', required=False)
@click.option('--format', 'book_format', type=click.Choice(['auto', 'txt', 'epub', 'pdf', 'docx', 'mobi', 'azw3', 'fb2', 'html', 'rtf']), help='书籍格式')
@click.option('--resume/--no-resume', default=True, help='是否恢复上次进度')
@click.option('--combine/--no-combine', default=True, help='是否合并所有章节')
@click.option('--output-format', type=click.Choice(['wav', 'mp3', 'm4b', 'flac']), default='wav', help='输出音频格式')
@click.option('--threads', default=4, type=int, help='并发线程数')
@click.option('--smart-tags/--no-smart-tags', default=True, help='启用智能标签')
@click.option('--auto-narrations/--no-auto-narrations', default=True, help='自动生成场景旁白')
def generate(api_key, project_dir, book_path, output_path, book_format, resume, combine, output_format, threads, smart_tags, auto_narrations):
    """
    📖 生成有声书

    从电子书文件生成有声书音频。
    支持对话格式自动识别和角色分配。
    """
    if not os.path.exists(book_path):
        click.echo(f"❌ 文件不存在: {book_path}")
        return

    generator = AudioBookGenerator(project_dir)

    if api_key:
        generator.init_tts_client(api_key)
    elif not generator.tts_client:
        api_key = os.environ.get("MIMO_API_KEY")
        if api_key:
            generator.init_tts_client(api_key)
        else:
            click.echo("❌ 请先设置API密钥")
            click.echo("   使用 'mimo init --api-key your-key' 或设置环境变量")
            return

    click.echo(f"📚 正在处理: {Path(book_path).name}")

    try:
        output_files = generator.generate(
            book_path=book_path,
            output_path=output_path,
            resume=resume,
            combine_all=combine
        )

        click.echo("✅ 生成完成！")
        for f in output_files:
            click.echo(f"   📄 {f}")

    except Exception as e:
        click.echo(f"❌ 生成失败: {e}")


@cli.command()
@click.option('--host', default='0.0.0.0', help='监听地址')
@click.option('--port', default=7860, type=int, help='监听端口')
@click.option('--api-key', help='MiMo API密钥')
@click.option('--project-dir', default='.', help='项目目录')
@click.option('--open-browser/--no-open-browser', default=True, help='自动打开浏览器')
def web(host, port, api_key, project_dir, open_browser):
    """
    🌐 启动Web界面

    启动图形化用户界面，在浏览器中访问 http://localhost:7860
    """
    try:
        from .web_ui import launch_web_ui
    except ImportError:
        click.echo("❌ Web界面依赖未安装")
        click.echo("   运行: pip install gradio>=4.0.0")
        return

    generator = AudioBookGenerator(project_dir)

    if api_key:
        generator.init_tts_client(api_key)
    elif os.environ.get("MIMO_API_KEY"):
        generator.init_tts_client(os.environ.get("MIMO_API_KEY"))

    click.echo(f"🚀 正在启动Web界面...")
    click.echo(f"   地址: http://{host}:{port}")
    click.echo(f"   按 Ctrl+C 停止服务")
    click.echo("")

    try:
        launch_web_ui(server_name=host, server_port=port)
    except KeyboardInterrupt:
        click.echo("\n👋 再见！")


@cli.group()
def character():
    """🎭 角色管理命令"""
    pass


@character.command('list')
@click.option('--project-dir', default='.', help='项目目录')
def list_characters(project_dir):
    """列出所有已配置的角色"""
    generator = AudioBookGenerator(project_dir)
    characters = generator.list_characters()

    if not characters:
        click.echo("⚠️  暂无配置的角色")
        return

    click.echo(f"\n📋 已配置角色 ({len(characters)}):")
    click.echo("-" * 80)
    for c in characters:
        char_type = c.type.value if hasattr(c.type, 'value') else str(c.type)
        voice_info = c.voice or c.description[:50] if c.description else "无"
        status = "✅ 启用" if c.enabled else "❌ 禁用"
        click.echo(f"  {c.name:12s} | {char_type:10s} | {voice_info} | {status}")
        if c.style_instructions:
            click.echo(f"                风格: {c.style_instructions}")
        click.echo("-" * 80)


@character.command('add-preset')
@click.option('--project-dir', default='.', help='项目目录')
@click.argument('name')
@click.argument('voice')
@click.option('--style', default='', help='风格指令')
def add_preset_character(project_dir, name, voice, style):
    """添加预置音色角色"""
    preset_voices = get_preset_voices()
    if voice not in preset_voices:
        click.echo(f"❌ 未知音色: {voice}")
        click.echo(f"   可用音色: {', '.join(preset_voices.keys())}")
        return

    char = Character(
        name=name,
        type=CharacterType.PRESET,
        voice=voice,
        style_instructions=style
    )

    generator = AudioBookGenerator(project_dir)
    if generator.add_character(char):
        click.echo(f"✅ 角色已添加: {name}")
    else:
        click.echo(f"⚠️  角色已存在: {name}")


@character.command('add-designed')
@click.option('--project-dir', default='.', help='项目目录')
@click.argument('name')
@click.argument('description', required=False)
@click.option('--template', help='使用音色模板')
@click.option('--style', default='', help='风格指令')
def add_designed_character(project_dir, name, description, template, style):
    """添加文本设计音色角色"""
    if template:
        if template not in VOICE_DESIGN_TEMPLATES:
            click.echo(f"❌ 未知模板: {template}")
            click.echo(f"   可用模板: {', '.join(VOICE_DESIGN_TEMPLATES.keys())}")
            return
        description = VOICE_DESIGN_TEMPLATES[template]
    elif not description:
        click.echo("❌ 请提供音色描述或使用 --template")
        return

    char = Character(
        name=name,
        type=CharacterType.VOICE_DESIGN,
        description=description,
        style_instructions=style
    )

    generator = AudioBookGenerator(project_dir)
    if generator.add_character(char):
        click.echo(f"✅ 角色已添加: {name}")
        click.echo(f"   描述: {description[:60]}...")
    else:
        click.echo(f"⚠️  角色已存在: {name}")


@character.command('remove')
@click.option('--project-dir', default='.', help='项目目录')
@click.argument('name')
def remove_character(project_dir, name):
    """删除角色"""
    generator = AudioBookGenerator(project_dir)
    if generator.remove_character(name):
        click.echo(f"✅ 角色已删除: {name}")
    else:
        click.echo(f"❌ 角色不存在: {name}")


@character.command('preview')
@click.option('--project-dir', default='.', help='项目目录')
@click.option('--api-key', help='MiMo API密钥')
@click.argument('name')
@click.argument('text', default="这是一段测试文本，用于试听音色效果。")
def preview_character(project_dir, api_key, name, text):
    """预览角色音色"""
    generator = AudioBookGenerator(project_dir)

    if api_key:
        generator.init_tts_client(api_key)
    elif not generator.tts_client:
        api_key = os.environ.get("MIMO_API_KEY")
        if api_key:
            generator.init_tts_client(api_key)
        else:
            click.echo("❌ 请先设置API密钥")
            return

    try:
        output_path = generator.preview_character(name, text)
        click.echo(f"✅ 预览音频已生成: {output_path}")
        click.echo(f"   可以用音频播放器打开测试")
    except Exception as e:
        click.echo(f"❌ 预览失败: {e}")


@cli.command('presets')
def list_presets():
    """列出所有可用的预置音色"""
    voices = get_preset_voices()
    click.echo("\n🎤 可用预置音色:")
    click.echo("-" * 60)
    for name, info in voices.items():
        click.echo(f"  {name:12s} | {info['language']:6s} | {info['gender']:4s}")
        click.echo(f"              描述: {info['description']}")
        click.echo("-" * 60)


@cli.command('templates')
def list_templates():
    """列出所有可用的音色设计模板"""
    click.echo("\n🎨 可用音色设计模板:")
    click.echo("-" * 60)
    for name, desc in VOICE_DESIGN_TEMPLATES.items():
        click.echo(f"  {name:12s}")
        click.echo(f"              {desc[:60]}...")
        click.echo("-" * 60)


@cli.command('formats')
def list_formats():
    """列出支持的电子书和音频格式"""
    click.echo("\n📚 支持的电子书格式:")
    click.echo("-" * 40)
    formats = [
        (".txt", "纯文本文件"),
        (".epub", "EPUB电子书"),
        (".pdf", "PDF文档"),
        (".docx", "Word文档"),
        (".mobi", "MOBI电子书"),
        (".azw3", "Kindle电子书"),
        (".fb2", "FictionBook电子书"),
        (".html", "HTML网页"),
        (".rtf", "富文本格式"),
    ]
    for ext, desc in formats:
        click.echo(f"  {ext:8s} - {desc}")

    click.echo("\n🎵 输出音频格式:")
    click.echo("-" * 40)
    audio_formats = [
        (".wav", "WAV无损高质量音频 (默认)"),
        (".mp3", "MP3压缩格式"),
        (".m4b", "M4B有声书专用格式"),
        (".flac", "FLAC无损压缩格式"),
    ]
    for ext, desc in audio_formats:
        click.echo(f"  {ext:8s} - {desc}")


@cli.command()
@click.option('--project-dir', default='.', help='项目目录')
@click.confirmation_option(prompt='确定要重置进度吗？')
def reset(project_dir):
    """重置项目进度"""
    generator = AudioBookGenerator(project_dir)
    generator.reset_progress()
    click.echo("✅ 进度已重置")


@cli.command()
@click.option('--project-dir', default='.', help='项目目录')
@click.argument('name', required=False)
def example(project_dir, name):
    """生成示例书籍文件"""
    example_texts = {
        "dialogue": """**旁白**: 清晨的阳光透过窗帘洒进房间，新的一天开始了。
小鸟在窗外欢快地歌唱，微风轻轻吹拂着窗帘。
**小明**: "小红，今天天气真不错啊！我们去公园散步吧。"
**小红**: "嗯...让我再睡五分钟...就五分钟，真的，最后一次。"
**旁白**: 小红不情愿地睁开眼睛，看到阳光明媚的窗外，顿时精神了不少。
**小红**: "好吧好吧，真是败给你了。我们先去吃点早餐吧，我饿了。"
**小明**: "没问题！想吃什么？豆浆油条还是包子？"
**小红**: "嗯...我想吃豆浆油条！小时候的味道！"
**小明**: "走着！我们去巷口那家老字号，他家的豆浆特别香浓！"
**旁白**: 两人高高兴兴地出门了。阳光洒在他们身上，一切都显得那么美好。""",

        "story": """在很久很久以前，有一座神秘的城堡坐落在高山之巅。
城堡里住着一位善良的公主，她每天都在花园里唱歌跳舞。
她的歌声优美动人，连森林里的小动物都时常来听。

有一天，一位年轻的旅人来到了城堡脚下。
他被公主的歌声深深吸引，决定爬上高山去见她。
山高路远，道路崎岖，但旅人没有放弃。
经过千辛万苦，旅人终于来到了城堡门前。

公主打开门，看到了风尘仆仆的年轻人。
年轻人向公主讲述了一路的艰辛，公主非常感动。
从此，他们过上了幸福快乐的生活。""",
    }

    if name:
        text = example_texts.get(name, example_texts["dialogue"])
    else:
        text = example_texts["dialogue"]

    example_path = Path(project_dir) / "example_story.txt"
    with open(example_path, "w", encoding="utf-8") as f:
        f.write(text)

    click.echo(f"✅ 示例文件已生成: {example_path}")
    click.echo("\n接下来可以：")
    click.echo("  1. 查看文件内容")
    click.echo("  2. 编辑文件添加自己的内容")
    click.echo("  3. 使用 'mimo generate example_story.txt' 生成有声书")


@cli.group('smart')
def smart():
    """✨ 智能工具集"""
    pass


@smart.command('analyze')
@click.argument('text')
def analyze_text(text):
    """分析文本情绪和风格"""
    from .smart_tags import SmartStyleGenerator

    generator = SmartStyleGenerator()
    result = generator.analyze_text(text)

    click.echo("\n📊 文本分析结果:")
    click.echo("-" * 50)
    if result["basic_emotion"]:
        click.echo(f"🎭 基础情绪: {result['basic_emotion']}")
    if result["complex_emotion"]:
        click.echo(f"💭 复杂情绪: {result['complex_emotion']}")
    if result["dialect"]:
        click.echo(f"🌍 方言: {result['dialect']}")
    if result["voice_type"]:
        click.echo(f"🎤 音色类型: {result['voice_type']}")
    if result["audio_effects"]:
        click.echo(f"🎶 音效: {', '.join(result['audio_effects'])}")

    click.echo(f"\n🎯 推荐标签:")
    click.echo(f"   {' '.join([f'({t})' for t in result['suggested_tags']])}")

    click.echo(f"\n📝 风格指令:")
    instruction = generator.generate_style_instruction(text)
    click.echo(f"   {instruction}")


@smart.command('emotions')
@click.argument('book_path')
def analyze_book_emotions(book_path):
    """分析书籍中所有对话的情绪"""
    from .smart_tags import EmotionAnalyzer
    from .book_parser import DialogueParser
    from .types import Character, CharacterType

    if not os.path.exists(book_path):
        click.echo(f"❌ 文件不存在: {book_path}")
        return

    with open(book_path, "r", encoding="utf-8") as f:
        text = f.read()

    default_chars = [
        Character(name="旁白", type=CharacterType.PRESET, voice="冰糖")
    ]

    dialogues = DialogueParser.extract_dialogue(text, default_chars)
    dialogue_list = [{"character": d.character_name, "text": d.text} for d in dialogues]

    analyzer = EmotionAnalyzer()
    results = analyzer.analyze_dialogue(dialogue_list)

    click.echo(f"\n📚 共分析 {len(results)} 条对话")

    emotion_count = {}
    for r in results:
        for emotion in r.get("emotions", []):
            emotion_count[emotion] = emotion_count.get(emotion, 0) + 1

    click.echo("\n📊 情绪分布:")
    for emotion, count in sorted(emotion_count.items(), key=lambda x: x[1], reverse=True):
        click.echo(f"   {emotion:12s} | {count:3d} 次")

    click.echo("\n📋 示例对话:")
    for r in results[:5]:
        if r.get("emotions"):
            click.echo(f"   {r['character']}: {r['text'][:40]}...")
            click.echo(f"         情绪: {', '.join(r['emotions'])}")


@smart.command('enhance')
@click.argument('book_path')
@click.option('--output', '-o', help='输出文件路径')
def enhance_book(book_path, output):
    """智能增强书籍文本（添加标签和旁白）"""
    from .scene_processor import auto_generate_narrations
    from .voice_adapter import TextPolisher

    if not os.path.exists(book_path):
        click.echo(f"❌ 文件不存在: {book_path}")
        return

    with open(book_path, "r", encoding="utf-8") as f:
        text = f.read()

    click.echo("📝 正在润色文本...")
    polisher = TextPolisher()
    polished = polisher.polish_for_tts(text)
    click.echo("✅ 文本润色完成")

    click.echo("🎭 正在添加场景旁白...")
    enhanced = auto_generate_narrations(polished, style="simple")
    click.echo("✅ 场景旁白添加完成")

    output_path = output or book_path.replace(".txt", "_enhanced.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(enhanced)

    click.echo(f"✅ 增强完成，输出: {output_path}")


@smart.command('narrate')
@click.argument('text')
def generate_narration(text):
    """生成场景旁白"""
    from .scene_processor import SceneAnalyzer, NarratorGenerator

    analyzer = SceneAnalyzer()
    narrator = NarratorGenerator()

    scene_obj = analyzer.analyze_scene(text)

    click.echo("\n🎬 场景分析:")
    click.echo("-" * 40)
    click.echo(f"   类型: {scene_obj.type.value}")
    click.echo(f"   氛围: {scene_obj.mood}")
    click.echo(f"   角色: {', '.join(scene_obj.characters) or '无'}")
    click.echo(f"   推荐: {scene_obj.suggested_voice_style}")

    click.echo("\n🎭 生成旁白:")
    narration = narrator.generate_scene_narration(scene_obj)
    click.echo(f"   {narration}")


@cli.group('batch')
def batch():
    """📦 批量处理命令"""
    pass


@batch.command('create-project')
@click.argument('name')
@click.option('--description', default='', help='项目描述')
def create_batch_project(name, description):
    """创建批处理项目"""
    from .batch_processor import ProjectManager

    pm = ProjectManager()
    project_id = pm.create_project(name, description)

    click.echo(f"✅ 项目已创建: {name}")
    click.echo(f"   ID: {project_id}")


@batch.command('add-book')
@click.argument('project_id')
@click.argument('book_path')
@click.option('--title', help='书名')
def add_book_to_project(project_id, book_path, title):
    """添加书籍到批处理项目"""
    from .batch_processor import ProjectManager

    pm = ProjectManager()
    if pm.add_book_to_project(project_id, book_path, title):
        click.echo(f"✅ 书籍已添加: {Path(book_path).name}")
    else:
        click.echo(f"❌ 添加失败，项目不存在")


@batch.command('list')
def list_batch_projects():
    """列出所有批处理项目"""
    from .batch_processor import ProjectManager

    pm = ProjectManager()
    projects = pm.list_projects()

    if not projects:
        click.echo("⚠️  暂无项目")
        return

    click.echo(f"\n📦 批处理项目 ({len(projects)}):")
    for p in projects:
        click.echo(f"   {p['name']}")
        click.echo(f"      ID: {p['id']}")
        click.echo(f"      书籍: {p['book_count']} 本")


if __name__ == '__main__':
    cli()
