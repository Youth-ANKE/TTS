import os
import json
import time
from typing import List, Dict, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from loguru import logger
import threading


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Task:
    id: str
    name: str
    task_type: str
    input_data: Dict
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: float = 0.0
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class Workflow:
    id: str
    name: str
    tasks: List[Task]
    status: TaskStatus = TaskStatus.PENDING
    results: Dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


class BatchProcessor:
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.workflows: Dict[str, Workflow] = {}
        self.tasks: Dict[str, Task] = {}
        self._lock = threading.Lock()

    def create_workflow(
        self,
        name: str,
        tasks_config: List[Dict]
    ) -> str:
        workflow_id = f"wf_{int(time.time())}"
        tasks = []

        for i, config in enumerate(tasks_config):
            task = Task(
                id=f"{workflow_id}_task_{i}",
                name=config.get("name", f"Task {i}"),
                task_type=config.get("type", "synthesize"),
                input_data=config.get("input", {}),
                metadata=config.get("metadata", {})
            )
            tasks.append(task)
            self.tasks[task.id] = task

        workflow = Workflow(
            id=workflow_id,
            name=name,
            tasks=tasks
        )

        with self._lock:
            self.workflows[workflow_id] = workflow

        return workflow_id

    def execute_workflow(
        self,
        workflow_id: str,
        task_processor: Callable[[Task], Any]
    ) -> Workflow:
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow not found: {workflow_id}")

        workflow.status = TaskStatus.RUNNING
        results = {}

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_task = {
                executor.submit(task_processor, task): task
                for task in workflow.tasks
            }

            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    task.status = TaskStatus.RUNNING
                    task.started_at = time.time()

                    result = future.result()
                    task.result = result
                    task.status = TaskStatus.COMPLETED
                    task.progress = 1.0

                    results[task.id] = result
                    logger.info(f"Task {task.name} completed")

                except Exception as e:
                    task.status = TaskStatus.FAILED
                    task.error = str(e)
                    logger.error(f"Task {task.name} failed: {e}")

                task.completed_at = time.time()

        workflow.results = results
        workflow.status = TaskStatus.COMPLETED

        return workflow

    def get_workflow_status(self, workflow_id: str) -> Optional[Dict]:
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return None

        total_tasks = len(workflow.tasks)
        completed = sum(1 for t in workflow.tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in workflow.tasks if t.status == TaskStatus.FAILED)

        return {
            "id": workflow.id,
            "name": workflow.name,
            "status": workflow.status.value,
            "progress": completed / total_tasks if total_tasks > 0 else 0,
            "total_tasks": total_tasks,
            "completed": completed,
            "failed": failed,
            "pending": total_tasks - completed - failed
        }

    def cancel_workflow(self, workflow_id: str) -> bool:
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return False

        for task in workflow.tasks:
            if task.status == TaskStatus.PENDING:
                task.status = TaskStatus.CANCELLED

        workflow.status = TaskStatus.CANCELLED
        return True


class MultiBookProcessor:
    def __init__(self, processor: 'AudioBookGenerator', max_concurrent: int = 2):
        self.processor = processor
        self.batch_processor = BatchProcessor(max_workers=max_concurrent)

    def batch_generate(
        self,
        book_configs: List[Dict]
    ) -> str:
        tasks_config = []

        for i, config in enumerate(book_configs):
            tasks_config.append({
                "name": config.get("name", f"Book {i+1}"),
                "type": "generate_audiobook",
                "input": {
                    "book_path": config["book_path"],
                    "output_path": config.get("output_path"),
                    "resume": config.get("resume", True),
                },
                "metadata": {
                    "index": i,
                    "total": len(book_configs)
                }
            })

        workflow_id = self.batch_processor.create_workflow(
            name=f"Batch Generate {len(book_configs)} Books",
            tasks_config=tasks_config
        )

        def process_task(task: Task) -> Dict:
            input_data = task.input_data
            logger.info(f"Processing: {input_data['book_path']}")

            try:
                result = self.processor.generate(
                    book_path=input_data["book_path"],
                    output_path=input_data.get("output_path"),
                    resume=input_data.get("resume", True),
                    combine_all=True
                )
                return {
                    "status": "success",
                    "output": result,
                    "book_path": input_data["book_path"]
                }
            except Exception as e:
                return {
                    "status": "failed",
                    "error": str(e),
                    "book_path": input_data["book_path"]
                }

        workflow = self.batch_processor.execute_workflow(workflow_id, process_task)
        return workflow_id

    def get_batch_status(self, workflow_id: str) -> Optional[Dict]:
        return self.batch_processor.get_workflow_status(workflow_id)


class ProjectManager:
    def __init__(self, projects_dir: str = "projects"):
        self.projects_dir = Path(projects_dir)
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self._projects: Dict[str, Dict] = {}
        self._load_projects()

    def _load_projects(self):
        for project_file in self.projects_dir.glob("*.json"):
            try:
                with open(project_file, "r", encoding="utf-8") as f:
                    project_data = json.load(f)
                    project_id = project_file.stem
                    self._projects[project_id] = project_data
            except Exception as e:
                logger.warning(f"Failed to load project {project_file}: {e}")

    def _save_project(self, project_id: str):
        project_file = self.projects_dir / f"{project_id}.json"
        with open(project_file, "w", encoding="utf-8") as f:
            json.dump(self._projects[project_id], f, ensure_ascii=False, indent=2)

    def create_project(
        self,
        name: str,
        description: str = "",
        characters: List[Dict] = None
    ) -> str:
        project_id = f"proj_{int(time.time())}"

        project = {
            "id": project_id,
            "name": name,
            "description": description,
            "created_at": time.time(),
            "updated_at": time.time(),
            "books": [],
            "characters": characters or [],
            "settings": {
                "output_format": "wav",
                "sample_rate": 24000,
                "pause_between_lines": 0.3
            }
        }

        self._projects[project_id] = project
        self._save_project(project_id)

        return project_id

    def add_book_to_project(
        self,
        project_id: str,
        book_path: str,
        title: str = "",
        chapters: List[int] = None
    ) -> bool:
        if project_id not in self._projects:
            return False

        book_entry = {
            "path": book_path,
            "title": title or Path(book_path).stem,
            "chapters": chapters or [],
            "status": "pending",
            "added_at": time.time()
        }

        self._projects[project_id]["books"].append(book_entry)
        self._projects[project_id]["updated_at"] = time.time()
        self._save_project(project_id)

        return True

    def update_project_status(
        self,
        project_id: str,
        book_index: int,
        status: str,
        output_path: str = None
    ) -> bool:
        if project_id not in self._projects:
            return False

        books = self._projects[project_id]["books"]
        if book_index >= len(books):
            return False

        books[book_index]["status"] = status
        if output_path:
            books[book_index]["output_path"] = output_path

        self._projects[project_id]["updated_at"] = time.time()
        self._save_project(project_id)

        return True

    def get_project(self, project_id: str) -> Optional[Dict]:
        return self._projects.get(project_id)

    def list_projects(self) -> List[Dict]:
        return [
            {
                "id": pid,
                "name": p["name"],
                "description": p.get("description", ""),
                "book_count": len(p.get("books", [])),
                "updated_at": p.get("updated_at", 0)
            }
            for pid, p in self._projects.items()
        ]

    def delete_project(self, project_id: str) -> bool:
        if project_id not in self._projects:
            return False

        project_file = self.projects_dir / f"{project_id}.json"
        if project_file.exists():
            project_file.unlink()

        del self._projects[project_id]
        return True


class PipelineBuilder:
    def __init__(self):
        self.steps: List[Dict] = []

    def add_step(
        self,
        name: str,
        func: Callable,
        params: Dict = None,
        condition: Callable = None
    ) -> 'PipelineBuilder':
        self.steps.append({
            "name": name,
            "func": func,
            "params": params or {},
            "condition": condition
        })
        return self

    def add_parse_step(self) -> 'PipelineBuilder':
        return self.add_step("parse", self._parse_text, {})

    def add_analyze_step(self) -> 'PipelineBuilder':
        return self.add_step("analyze", self._analyze_content, {})

    def add_enhance_step(self, add_narrations: bool = True) -> 'PipelineBuilder':
        return self.add_step(
            "enhance",
            self._enhance_content,
            {"add_narrations": add_narrations}
        )

    def add_synthesize_step(self) -> 'PipelineBuilder':
        return self.add_step("synthesize", self._synthesize_text, {})

    def execute(self, initial_data: Any) -> Dict:
        results = {
            "success": True,
            "steps_completed": [],
            "results": {},
            "errors": []
        }

        data = initial_data

        for i, step in enumerate(self.steps):
            try:
                if step["condition"] and not step["condition"](data):
                    logger.info(f"Step {step['name']} skipped due to condition")
                    continue

                logger.info(f"Executing step: {step['name']}")
                data = step["func"](data, **step["params"])

                results["steps_completed"].append(step["name"])
                results["results"][step["name"]] = data

            except Exception as e:
                logger.error(f"Step {step['name']} failed: {e}")
                results["success"] = False
                results["errors"].append({
                    "step": step["name"],
                    "error": str(e)
                })
                break

        results["final_data"] = data
        return results

    @staticmethod
    def _parse_text(text: str, **kwargs) -> List[Dict]:
        from .book_parser import DialogueParser
        from .types import Character, CharacterType

        default_chars = [
            Character(name="旁白", type=CharacterType.PRESET, voice="冰糖")
        ]

        dialogues = DialogueParser.extract_dialogue(text, default_chars)
        return [{"character": d.character_name, "text": d.text} for d in dialogues]

    @staticmethod
    def _analyze_content(dialogues: List[Dict], **kwargs) -> List[Dict]:
        from .smart_tags import EmotionAnalyzer

        analyzer = EmotionAnalyzer()
        return analyzer.analyze_dialogue(dialogues)

    @staticmethod
    def _enhance_content(data: List[Dict], **kwargs) -> List[Dict]:
        from .voice_adapter import TextPolisher

        polisher = TextPolisher()
        enhanced = []

        for item in data:
            enhanced_text = polisher.polish_for_tts(item.get("text", ""))
            enhanced.append({
                **item,
                "text": enhanced_text,
                "emotions": item.get("emotions", []),
                "suggested_tags": item.get("suggested_tags", [])
            })

        return enhanced

    @staticmethod
    def _synthesize_text(data: List[Dict], **kwargs) -> List[bytes]:
        return []


def create_batch_workflow(
    books: List[Dict],
    max_concurrent: int = 2
) -> MultiBookProcessor:
    from .generator import AudioBookGenerator

    processor = AudioBookProcessor()
    return processor


def create_pipeline(*steps) -> PipelineBuilder:
    builder = PipelineBuilder()
    for step in steps:
        if callable(step):
            builder.add_step(step.__name__, step)
        elif isinstance(step, dict):
            builder.add_step(**step)
    return builder
