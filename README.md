# 🎧 MiMo有声书生成器 v2.1

基于小米MiMo语音合成API的专业多人有声书制作工具。

---

## 🌟 功能特性

### 🎤 三种音色模式
- **预置音色**：冰糖、茉莉、苏打、白桦、Mia、Chloe、Milo、Dean
- **文本设计**：通过描述文字生成自定义音色
- **音色克隆**：上传音频样本，复刻特定声音

### 📚 多格式支持
- **电子书格式**：TXT、EPUB、PDF、DOCX、MOBI、AZW3、FB2、HTML、RTF
- **音频输出**：WAV、MP3、M4B、FLAC

### ✨ 智能功能
- **情绪分析**：自动识别对话情绪
- **场景感知**：根据场景自动生成旁白
- **风格标签**：智能生成MiMo风格标签
- **方言识别**：东北话、四川话、河南话、粤语、台湾腔等
- **文本润色**：优化文本便于TTS朗读

### 👥 角色管理
- 添加、删除、预览角色
- 性格模板（活泼、沉稳、傲娇、腹黑、温柔、暴躁、高冷、话痨）
- 音色模板（老爷爷、老奶奶、小男孩、小女孩、御姐、正太、主播、评书、深夜电台、古装美人）

### 📦 批量处理
- 工作流管道
- 项目管理
- 并发处理

### 🖥️ 用户界面
- **Web界面**：Gradio图形化操作（推荐）
- **命令行**：完整的CLI工具
- **打包应用**：支持Windows打包

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

#### 方法一：环境变量
```bash
# Windows
set MIMO_API_KEY=your-api-key

# Linux/Mac
export MIMO_API_KEY=your-api-key
```

#### 方法二：.env文件
创建 `.env` 文件：
```env
MIMO_API_KEY=your-api-key
WEB_HOST=0.0.0.0
WEB_PORT=7860
```

#### 方法三：命令行初始化
```bash
python mimo.py init --api-key your-api-key
```

### 3. 运行

#### 方式一：Web界面（推荐）
```bash
# Windows
快速启动.bat

# 或通用
python mimo.py web

# 或直接
python run_web_ui.py
```

然后在浏览器打开 `http://localhost:7860`

#### 方式二：命令行
```bash
# 生成示例文件
python mimo.py example

# 生成有声书
python mimo.py generate example_story.txt

# 查看帮助
python mimo.py --help
```

---

## 📖 使用指南

### 对话格式

支持多种对话格式，自动识别角色：

#### 格式1：Markdown（推荐）
```markdown
**旁白**: 清晨的阳光洒进房间。
**小明**: "你好！"
**小红**: "你好！"
```

#### 格式2：括号
```markdown
【旁白】: 清晨的阳光洒进房间。
【小明】: "你好！"
```

#### 格式3：简单格式
```markdown
旁白: 清晨的阳光洒进房间。
小明: "你好！"
```

### 音色标签

MiMo支持使用标签控制音色风格：

#### 情绪标签
```
(开心)、(悲伤)、(愤怒)、(恐惧)、(惊讶)、(平静)、(温柔)、(兴奋)、(委屈)、(无奈)
```

#### 方言标签
```
(东北话)、(四川话)、(河南话)、(粤语)、(台湾腔)
```

#### 音色标签
```
(磁性)、(清亮)、(甜美)、(醇厚)、(空灵)、(苍老)
```

### 智能工具使用

#### 分析文本情绪
```bash
python mimo.py smart analyze "你好，很高兴认识你！"
```

#### 分析整本书情绪
```bash
python mimo.py smart emotions book.txt
```

#### 增强书籍文本
```bash
python mimo.py smart enhance book.txt -o enhanced.txt
```

#### 生成场景旁白
```bash
python mimo.py smart narrate "清晨的阳光洒进房间"
```

---

## 📋 命令参考

### 基础命令

```bash
# 初始化项目
mimo init --api-key your-key

# 启动Web界面
mimo web

# 生成有声书
mimo generate book.txt

# 列出预置音色
mimo presets

# 列出音色模板
mimo templates

# 查看支持格式
mimo formats

# 生成示例
mimo example
```

### 角色管理

```bash
# 列出角色
mimo character list

# 添加预置音色角色
mimo character add-preset "旁白" 冰糖 --style "叙述语调"

# 添加文本设计角色
mimo character add-designed "小精灵" --template "小女孩"

# 添加克隆音色角色
mimo character add-cloned "我的声音" voice.wav

# 预览角色
mimo character preview "旁白"

# 删除角色
mimo character remove "旁白"
```

### 智能工具

```bash
# 分析文本
mimo smart analyze "文本内容"

# 分析整本书情绪
mimo smart emotions book.txt

# 增强文本
mimo smart enhance book.txt

# 生成旁白
mimo smart narrate "场景描述"
```

### 批量处理

```bash
# 创建项目
mimo batch create-project "我的书单"

# 添加书籍
mimo batch add-book project-id book.txt

# 列出项目
mimo batch list
```

---

## 🎭 音色配置

### 预置音色

| 音色 | 语言 | 性别 | 特点 |
|------|------|------|------|
| 冰糖 | 中文 | 女 | 清脆甜美 |
| 茉莉 | 中文 | 女 | 温柔知性 |
| 苏打 | 中文 | 男 | 阳光活力 |
| 白桦 | 中文 | 男 | 沉稳磁性 |
| Mia | 英文 | 女 | 活泼甜美 |
| Chloe | 英文 | 女 | 优雅成熟 |
| Milo | 英文 | 男 | 温暖亲切 |
| Dean | 英文 | 男 | 低沉磁性 |

### 音色设计模板

| 模板 | 描述 |
|------|------|
| 老爷爷 | 北方口音，语速缓慢，嗓音沙哑 |
| 老奶奶 | 南方口音，温柔慈祥 |
| 小男孩 | 稚嫩清脆，充满活力 |
| 小女孩 | 甜美活泼，俏皮可爱 |
| 御姐 | 成熟优雅，嗓音甜美 |
| 正太 | 阳光可爱，充满朝气 |
| 新闻主播 | 专业播音，语调平稳 |
| 评书先生 | 传统评书，语言生动 |
| 深夜电台 | 低沉温柔，富有磁性 |
| 古装美人 | 古典优雅，温婉贤淑 |

### 场景氛围模板

| 场景 | 氛围 | 推荐音色 |
|------|------|----------|
| 黎明 | 宁静祥和 | 冰糖/茉莉 |
| 黑夜 | 神秘低沉 | 白桦/Dean |
| 雨天 | 忧郁惆怅 | 茉莉/Chloe |
| 风暴 | 紧张激烈 | 苏打/Milo |
| 战场 | 慷慨激昂 | 白桦/Dean |
| 森林 | 清新自然 | 冰糖/Mia |
| 海边 | 宽广浪漫 | 茉莉/Chloe |

---

## 📁 项目结构

```
mimo_audiobook/
├── __init__.py              # 包入口
├── types.py                 # 数据类型定义
├── tts_client.py            # TTS客户端
├── book_parser.py           # 书籍解析
├── audio_processor.py       # 音频处理
├── audio_utils.py           # 音频工具
├── ebook_converter.py       # 电子书格式转换
├── project_manager.py       # 项目管理
├── smart_tags.py            # 智能标签生成
├── voice_adapter.py         # 角色语音适配
├── scene_processor.py       # 场景感知处理
├── batch_processor.py       # 批量处理
├── web_ui.py                # Web界面
└── cli.py                   # 命令行界面
```

---

## 🔧 高级功能

### 自定义音色设计

```python
from mimo_audiobook import Character, CharacterType, AudioBookGenerator

# 创建自定义音色
char = Character(
    name="神秘人",
    type=CharacterType.VOICE_DESIGN,
    description="低沉神秘的男性声音，语速缓慢，略带沙哑",
    style_instructions="用神秘悬疑的语气"
)

generator = AudioBookGenerator()
generator.add_character(char)
```

### 情绪分析使用

```python
from mimo_audiobook import SmartStyleGenerator, EmotionAnalyzer

# 分析单句
generator = SmartStyleGenerator()
result = generator.analyze_text("你好！")

# 分析多句
analyzer = EmotionAnalyzer()
dialogues = [
    {"character": "小明", "text": "你好！"},
    {"character": "小红", "text": "再见！"},
]
results = analyzer.analyze_dialogue(dialogues)
```

### 场景感知处理

```python
from mimo_audiobook import SceneAnalyzer, NarratorGenerator

analyzer = SceneAnalyzer()
narrator = NarratorGenerator()

scene = analyzer.analyze_scene("清晨的阳光洒进房间")
narration = narrator.generate_scene_narration(scene)
```

---

## 🐳 Docker部署

### 使用Docker Compose
```bash
docker-compose up -d
```

### 手动构建
```bash
# 构建镜像
docker build -t mimo-audiobook .

# 运行容器
docker run -d -p 7860:7860 \
  -e MIMO_API_KEY=your-key \
  -v $(pwd)/books:/app/books \
  -v $(pwd)/output:/app/output \
  mimo-audiobook
```

---

## 📦 打包为Windows应用

### 使用PyInstaller

1. 安装依赖
```bash
pip install pyinstaller
```

2. 运行打包脚本
```bash
build.bat
```

3. 或手动执行
```bash
pyinstaller --onefile --name "mimo-audiobook" mimo.py
```

### 生成的文件
- `dist/mimo-audiobook.exe` - 可执行文件
- `dist/` 目录下包含所有依赖

---

## 🔍 故障排除

### 常见问题

#### Q: 提示找不到API密钥
A: 使用 `mimo init --api-key your-key` 初始化，或设置 `MIMO_API_KEY` 环境变量。

#### Q: 电子书无法解析
A: 确保使用支持的格式。对于PDF或复杂格式，建议先转换为TXT。

#### Q: 音频格式转换失败
A: 确保已安装FFmpeg。Windows下载FFmpeg并添加到PATH，Linux使用包管理器安装。

#### Q: Web界面无法启动
A: 检查端口7860是否被占用，或使用 `mimo web --port 8080` 指定其他端口。

### 安装FFmpeg

#### Windows
1. 下载 https://www.gyan.dev/ffmpeg/builds/
2. 解压到某个目录
3. 将bin目录添加到系统PATH

#### Linux
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# CentOS/RHEL
sudo yum install ffmpeg
```

#### macOS
```bash
brew install ffmpeg
```

---

## 📚 相关文档

- [MiMo API文档](https://platform.xiaomimimo.com/docs)
- [Gradio文档](https://gradio.app/docs)
- [Click文档](https://click.palletsprojects.com/)

---

## 📜 许可证

MIT License

---

## 🤝 贡献

欢迎提交问题和PR！

---

## 📞 联系方式

如有问题，请提交Issue。

---

## 🎉 更新日志

### v2.1.0
- 增强Web界面，添加智能工具
- 优化CLI体验，添加更多命令
- 添加Windows启动脚本
- 添加PyInstaller打包配置
- 添加场景感知功能
- 添加批量处理
- 完整的项目管理

### v2.0.0
- 重构项目架构
- 添加文本设计和音色克隆
- 添加电子书格式转换
- 添加音频处理工具
- 添加Web界面
- 添加CLI工具
- 添加Docker支持

### v1.0.0
- 基础功能实现
- 预置音色支持
- 简单的文本解析
