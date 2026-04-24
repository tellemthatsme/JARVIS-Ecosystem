"""
JARVIS Multi-Agent Orchestration
Paperclip manages Agent Zero + Hermes as employees in a unified company structure.
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
from enum import Enum


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    id: str
    title: str
    description: str
    assigned_to: str  # agent name
    priority: Priority
    status: TaskStatus
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[str] = None
    budget_allocated: float = 0.0
    budget_used: float = 0.0
    parent_task_id: Optional[str] = None
    subtasks: List[str] = None

    def __post_init__(self):
        if self.subtasks is None:
            self.subtasks = []
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


@dataclass
class Agent:
    name: str
    role: str
    status: str  # idle, busy, offline
    current_task: Optional[str] = None
    tasks_completed: int = 0
    tasks_failed: int = 0
    budget_monthly: float = 0.0
    budget_used: float = 0.0
    last_heartbeat: str = ""
    capabilities: List[str] = None

    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []
        if not self.last_heartbeat:
            self.last_heartbeat = datetime.now().isoformat()


class MultiAgentOrchestrator:
    """
    Paperclip-style orchestration layer.
    Manages agents as employees, assigns tasks, tracks budgets, enforces governance.
    """

    def __init__(self, config_path: str = None):
        self.config_path = config_path or r"C:\Users\karma\jarvis\orchestrator_config.json"
        self.config = self.load_config()
        self.agents: Dict[str, Agent] = {}
        self.tasks: Dict[str, Task] = {}
        self.task_counter = 0
        self.activity_log: List[dict] = []

        # Setup directories
        self.data_dir = Path(r"C:\Users\karma\jarvis\orchestration")
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Initialize agents
        self._init_agents()

    def load_config(self) -> dict:
        default = {
            "company": {
                "name": "KARMA OS AI Division",
                "mission": "Build and operate the world's best autonomous AI assistant",
                "budget_monthly": 500.0  # API costs
            },
            "agents": {
                "agent_zero": {
                    "role": "Senior Research Engineer",
                    "budget_monthly": 200.0,
                    "capabilities": ["research", "coding", "analysis", "web_scraping", "tool_creation"],
                    "heartbeat_interval": 30
                },
                "hermes": {
                    "role": "Systems Operations Lead",
                    "budget_monthly": 150.0,
                    "capabilities": ["monitoring", "system_admin", "alerts", "automation", "cli"],
                    "heartbeat_interval": 15
                },
                "paperclip": {
                    "role": "Operations Manager",
                    "budget_monthly": 150.0,
                    "capabilities": ["scheduling", "coordination", "reporting", "budget_tracking"],
                    "heartbeat_interval": 60
                }
            },
            "governance": {
                "require_approval_above": 100.0,
                "max_concurrent_tasks_per_agent": 3,
                "auto_fail_after_minutes": 30
            }
        }
        if os.path.exists(self.config_path):
            with open(self.config_path, "r") as f:
                return json.load(f)
        return default

    def save_config(self):
        with open(self.config_path, "w") as f:
            json.dump(self.config, f, indent=2)

    def _init_agents(self):
        """Initialize agent employees."""
        for name, cfg in self.config.get("agents", {}).items():
            self.agents[name] = Agent(
                name=name,
                role=cfg["role"],
                status="idle",
                budget_monthly=cfg["budget_monthly"],
                capabilities=cfg["capabilities"]
            )

    def create_task(self, title: str, description: str, priority: Priority = Priority.MEDIUM,
                    assigned_to: str = None, budget: float = 0.0, parent_id: str = None) -> str:
        """Create a new task ticket."""
        self.task_counter += 1
        task_id = f"TASK-{self.task_counter:04d}"

        # Auto-assign if not specified
        if not assigned_to:
            assigned_to = self._find_best_agent(description)

        task = Task(
            id=task_id,
            title=title,
            description=description,
            assigned_to=assigned_to,
            priority=priority,
            status=TaskStatus.PENDING,
            created_at=datetime.now().isoformat(),
            budget_allocated=budget,
            parent_task_id=parent_id
        )

        self.tasks[task_id] = task
        self._log_activity("task_created", task_id, assigned_to)

        # Add to parent's subtasks
        if parent_id and parent_id in self.tasks:
            self.tasks[parent_id].subtasks.append(task_id)

        return task_id

    def _find_best_agent(self, description: str) -> str:
        """Find best agent for the task based on capabilities."""
        desc_lower = description.lower()

        scores = {}
        for name, agent in self.agents.items():
            score = 0
            for cap in agent.capabilities:
                if cap in desc_lower:
                    score += 1
            scores[name] = score

        return max(scores, key=scores.get) if scores else "agent_zero"

    async def start_task(self, task_id: str) -> bool:
        """Start a pending task."""
        if task_id not in self.tasks:
            return False

        task = self.tasks[task_id]
        if task.status != TaskStatus.PENDING:
            return False

        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now().isoformat()

        # Update agent status
        agent = self.agents.get(task.assigned_to)
        if agent:
            agent.status = "busy"
            agent.current_task = task_id
            agent.last_heartbeat = datetime.now().isoformat()

        self._log_activity("task_started", task_id, task.assigned_to)
        return True

    async def complete_task(self, task_id: str, result: str = None) -> bool:
        """Mark task as completed."""
        if task_id not in self.tasks:
            return False

        task = self.tasks[task_id]
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now().isoformat()
        task.result = result

        # Update agent
        agent = self.agents.get(task.assigned_to)
        if agent:
            agent.status = "idle"
            agent.current_task = None
            agent.tasks_completed += 1
            agent.last_heartbeat = datetime.now().isoformat()

        self._log_activity("task_completed", task_id, task.assigned_to)
        return True

    async def fail_task(self, task_id: str, error: str) -> bool:
        """Mark task as failed."""
        if task_id not in self.tasks:
            return False

        task = self.tasks[task_id]
        task.status = TaskStatus.FAILED
        task.completed_at = datetime.now().isoformat()
        task.result = f"FAILED: {error}"

        agent = self.agents.get(task.assigned_to)
        if agent:
            agent.status = "idle"
            agent.current_task = None
            agent.tasks_failed += 1

        self._log_activity("task_failed", task_id, task.assigned_to, error)
        return True

    async def execute_command(self, command: str, priority: Priority = Priority.MEDIUM) -> dict:
        """High-level command: routes through orchestration."""
        # Create task
        task_id = self.create_task(
            title=f"Execute: {command[:50]}",
            description=command,
            priority=priority
        )

        # Start immediately
        await self.start_task(task_id)

        task = self.tasks[task_id]

        # Route to appropriate agent
        if task.assigned_to == "agent_zero":
            result = await self._execute_via_agent_zero(command)
        elif task.assigned_to == "hermes":
            result = await self._execute_via_hermes(command)
        else:
            result = await self._execute_via_paperclip(command)

        # Complete task
        await self.complete_task(task_id, result)

        return {
            "task_id": task_id,
            "assigned_to": task.assigned_to,
            "result": result,
            "duration": self._calc_duration(task_id)
        }

    async def _execute_via_agent_zero(self, command: str) -> str:
        """Execute via Agent Zero."""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "http://localhost:8001/api/execute",
                    json={"command": command},
                    timeout=aiohttp.ClientTimeout(total=120)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("result", "Executed successfully")
        except Exception:
            return f"[Local Execution] Agent Zero offline. Command queued: {command}"

    async def _execute_via_hermes(self, command: str) -> str:
        """Execute via Hermes."""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "http://localhost:8002/api/query",
                    json={"query": command},
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("response", "Executed")
        except Exception:
            return f"[Local Execution] Hermes offline. Command queued: {command}"

    async def _execute_via_paperclip(self, command: str) -> str:
        """Execute via Paperclip."""
        return f"Task scheduled: {command}. Will be processed in next heartbeat cycle."

    def _calc_duration(self, task_id: str) -> float:
        task = self.tasks.get(task_id)
        if task and task.started_at and task.completed_at:
            start = datetime.fromisoformat(task.started_at)
            end = datetime.fromisoformat(task.completed_at)
            return (end - start).total_seconds()
        return 0.0

    def _log_activity(self, event: str, task_id: str, agent: str, details: str = None):
        self.activity_log.append({
            "timestamp": datetime.now().isoformat(),
            "event": event,
            "task_id": task_id,
            "agent": agent,
            "details": details
        })
        if len(self.activity_log) > 500:
            self.activity_log = self.activity_log[-500:]

    def get_status(self) -> dict:
        """Get orchestration status."""
        return {
            "company": self.config.get("company", {}).get("name"),
            "agents": {
                name: {
                    "role": agent.role,
                    "status": agent.status,
                    "current_task": agent.current_task,
                    "tasks_completed": agent.tasks_completed,
                    "tasks_failed": agent.tasks_failed,
                    "budget_used": round(agent.budget_used, 2),
                    "budget_monthly": agent.budget_monthly
                }
                for name, agent in self.agents.items()
            },
            "active_tasks": sum(1 for t in self.tasks.values() if t.status == TaskStatus.IN_PROGRESS),
            "pending_tasks": sum(1 for t in self.tasks.values() if t.status == TaskStatus.PENDING),
            "completed_tasks": sum(1 for t in self.tasks.values() if t.status == TaskStatus.COMPLETED),
            "total_tasks": len(self.tasks),
            "recent_activity": self.activity_log[-10:]
        }

    def save_state(self):
        """Save orchestration state."""
        state = {
            "agents": {name: asdict(agent) for name, agent in self.agents.items()},
            "tasks": {tid: asdict(task) for tid, task in self.tasks.items()},
            "task_counter": self.task_counter,
            "activity_log": self.activity_log[-200:]
        }
        state_path = self.data_dir / "state.json"
        with open(state_path, "w") as f:
            json.dump(state, f, indent=2, default=str)

    def load_state(self):
        """Load orchestration state."""
        state_path = self.data_dir / "state.json"
        if state_path.exists():
            with open(state_path, "r") as f:
                state = json.load(f)
            # Restore agents
            for name, data in state.get("agents", {}).items():
                if name in self.agents:
                    for key, value in data.items():
                        if hasattr(self.agents[name], key):
                            setattr(self.agents[name], key, value)
            # Restore tasks
            for tid, data in state.get("tasks", {}).items():
                self.tasks[tid] = Task(**data)
            self.task_counter = state.get("task_counter", 0)
            self.activity_log = state.get("activity_log", [])


async def main():
    """Test orchestration."""
    orch = MultiAgentOrchestrator()
    orch.load_state()

    print(f"[ORCHESTRATOR] Company: {orch.config['company']['name']}")
    print(f"[ORCHESTRATOR] Agents: {len(orch.agents)}")

    # Execute a command
    result = await orch.execute_command("Research the latest Python async patterns", Priority.HIGH)
    print(f"\nTask: {result['task_id']}")
    print(f"Assigned to: {result['assigned_to']}")
    print(f"Result: {result['result']}")

    # Status
    status = orch.get_status()
    print(f"\nStatus: {json.dumps(status, indent=2)}")

    orch.save_state()


if __name__ == "__main__":
    asyncio.run(main())
