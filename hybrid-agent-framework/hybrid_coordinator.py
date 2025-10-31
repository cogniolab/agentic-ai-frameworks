"""
Hybrid Agent Framework - Core Coordinator
Combines OpenAI Agents SDK with Claude Agent SDK for production-ready AI systems.

This example demonstrates:
- Intelligent routing between OpenAI and Claude
- Handoff protocol for seamless agent transitions
- Hybrid workflows (Plan → Execute → Verify)
- Guardrails and security controls
"""

import os
import json
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass
from datetime import datetime


class TaskType(Enum):
    """Types of tasks that can be routed to different agents"""
    CONVERSATION = "conversation"
    SYSTEM_OPERATION = "system_operation"
    RESEARCH = "research"
    ANALYSIS = "analysis"
    CODE_REVIEW = "code_review"
    DOCUMENT_ANALYSIS = "document_analysis"


class Platform(Enum):
    """Available AI platforms"""
    OPENAI = "openai"
    CLAUDE = "claude"
    HYBRID = "hybrid"


@dataclass
class Task:
    """Task definition with routing metadata"""
    id: str
    type: TaskType
    description: str
    requires_system_access: bool = False
    requires_multi_step: bool = False
    requires_file_operations: bool = False
    context: Optional[Dict[str, Any]] = None
    platform: Optional[Platform] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type.value,
            "description": self.description,
            "requires_system_access": self.requires_system_access,
            "requires_multi_step": self.requires_multi_step,
            "requires_file_operations": self.requires_file_operations,
            "context": self.context or {},
            "platform": self.platform.value if self.platform else None
        }


class AgentResult:
    """Result from agent execution"""
    def __init__(self, success: bool, data: Any, platform: Platform,
                 execution_time: float, handoff_to: Optional[str] = None):
        self.success = success
        self.data = data
        self.platform = platform
        self.execution_time = execution_time
        self.handoff_to = handoff_to
        self.timestamp = datetime.now().isoformat()


class Guardrails:
    """Security and safety guardrails for agent operations"""

    # Commands that are completely blocked
    BLOCKED_COMMANDS = [
        "DROP TABLE", "DELETE FROM", "TRUNCATE",
        "rm -rf /", "mkfs", "dd if=",
        ":(){ :|:& };:"  # Fork bomb
    ]

    # Commands that require human approval
    APPROVAL_REQUIRED = [
        "sudo", "chmod 777", "chown",
        "apt install", "pip install --upgrade",
        "git push --force"
    ]

    # Allowed safe commands
    WHITELIST = [
        "ls", "cat", "grep", "find", "echo",
        "git status", "git diff", "git log",
        "python", "node", "npm test"
    ]

    @staticmethod
    def validate_command(command: str) -> tuple[bool, str]:
        """
        Validate if command is safe to execute
        Returns: (is_safe, message)
        """
        # Check blocked commands
        for blocked in Guardrails.BLOCKED_COMMANDS:
            if blocked.lower() in command.lower():
                return False, f"BLOCKED: Command contains dangerous operation: {blocked}"

        # Check approval required
        for restricted in Guardrails.APPROVAL_REQUIRED:
            if restricted.lower() in command.lower():
                return False, f"APPROVAL_REQUIRED: Command needs human approval: {restricted}"

        return True, "Command validated"

    @staticmethod
    def validate_file_operation(operation: str, path: str) -> tuple[bool, str]:
        """Validate file operations"""
        dangerous_paths = ["/etc", "/sys", "/proc", "/boot", "/dev"]

        for dangerous_path in dangerous_paths:
            if path.startswith(dangerous_path):
                return False, f"BLOCKED: Cannot modify system path: {path}"

        return True, "File operation validated"


class IntelligentRouter:
    """Routes tasks to optimal platform based on requirements"""

    @staticmethod
    def route(task: Task) -> Platform:
        """
        Determine optimal platform for task execution

        Routing logic:
        - System access needed → Claude (has system-level execution)
        - File operations → Claude (better file handling)
        - Multi-step complex reasoning → Hybrid (plan with OpenAI, execute with Claude)
        - Analysis/conversation → OpenAI (better orchestration)
        """
        if task.platform:
            # Explicit platform override
            return task.platform

        # System operations → Claude
        if task.requires_system_access or task.requires_file_operations:
            return Platform.CLAUDE

        # Multi-step tasks → Hybrid workflow
        if task.requires_multi_step:
            return Platform.HYBRID

        # Default to OpenAI for orchestration and analysis
        if task.type in [TaskType.CONVERSATION, TaskType.ANALYSIS]:
            return Platform.OPENAI

        # Code review and research → Claude (deep analysis)
        if task.type in [TaskType.CODE_REVIEW, TaskType.RESEARCH]:
            return Platform.CLAUDE

        # Default: OpenAI
        return Platform.OPENAI

    @staticmethod
    def explain_routing(task: Task) -> str:
        """Explain why a task was routed to specific platform"""
        platform = IntelligentRouter.route(task)

        reasons = []
        if task.requires_system_access:
            reasons.append("needs system access")
        if task.requires_file_operations:
            reasons.append("requires file operations")
        if task.requires_multi_step:
            reasons.append("multi-step workflow")
        if task.type == TaskType.CODE_REVIEW:
            reasons.append("code review task")

        reason_str = ", ".join(reasons) if reasons else "default routing"
        return f"Routed to {platform.value}: {reason_str}"


class HandoffProtocol:
    """Manages handoffs between OpenAI and Claude agents"""

    def __init__(self):
        self.handoff_history: List[Dict[str, Any]] = []

    def create_handoff(self, from_platform: Platform, to_platform: Platform,
                      context: Dict[str, Any], reason: str) -> Dict[str, Any]:
        """Create a handoff package with context"""
        handoff = {
            "from": from_platform.value,
            "to": to_platform.value,
            "context": context,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
            "handoff_id": f"handoff_{len(self.handoff_history)}"
        }
        self.handoff_history.append(handoff)
        return handoff

    def get_handoff_context(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve handoff context by ID"""
        for handoff in self.handoff_history:
            if handoff["handoff_id"] == handoff_id:
                return handoff
        return None


class OpenAIAgent:
    """OpenAI agent for orchestration and analysis"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.name = "OpenAI Coordinator"

    def handle_task(self, task: Task, handoff_context: Optional[Dict] = None) -> AgentResult:
        """
        Handle tasks using OpenAI SDK

        Note: This is a template. In production, integrate with actual OpenAI Agents SDK:
        from openai import OpenAI
        client = OpenAI()
        agent = client.beta.agents.create(...)
        """
        import time
        start_time = time.time()

        print(f"[OpenAI Agent] Processing: {task.description}")

        # Simulate OpenAI agent processing
        # In production, use actual OpenAI Agents SDK
        result_data = {
            "agent": "openai",
            "task_id": task.id,
            "analysis": f"OpenAI analyzed: {task.description}",
            "handoff_context": handoff_context
        }

        # Determine if handoff needed
        handoff_to = None
        if task.requires_system_access:
            handoff_to = "claude_executor"
            result_data["next_action"] = "Handing off to Claude for system execution"

        execution_time = time.time() - start_time
        return AgentResult(
            success=True,
            data=result_data,
            platform=Platform.OPENAI,
            execution_time=execution_time,
            handoff_to=handoff_to
        )


class ClaudeAgent:
    """Claude agent for system execution and deep research"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.name = "Claude Executor"

    def handle_task(self, task: Task, handoff_context: Optional[Dict] = None) -> AgentResult:
        """
        Handle tasks using Claude Agent SDK

        Note: This is a template. In production, integrate with actual Claude Agent SDK:
        from anthropic import Anthropic
        client = Anthropic()
        """
        import time
        start_time = time.time()

        print(f"[Claude Agent] Processing: {task.description}")

        # Validate with guardrails
        if task.context and "command" in task.context:
            is_safe, message = Guardrails.validate_command(task.context["command"])
            if not is_safe:
                return AgentResult(
                    success=False,
                    data={"error": message},
                    platform=Platform.CLAUDE,
                    execution_time=time.time() - start_time
                )

        # Simulate Claude agent processing
        # In production, use actual Claude Agent SDK
        result_data = {
            "agent": "claude",
            "task_id": task.id,
            "execution": f"Claude executed: {task.description}",
            "handoff_context": handoff_context
        }

        # Determine if handoff needed (back to OpenAI for verification)
        handoff_to = None
        if task.requires_multi_step:
            handoff_to = "openai_validator"
            result_data["next_action"] = "Handing off to OpenAI for validation"

        execution_time = time.time() - start_time
        return AgentResult(
            success=True,
            data=result_data,
            platform=Platform.CLAUDE,
            execution_time=execution_time,
            handoff_to=handoff_to
        )


class HybridAgentFramework:
    """Main framework coordinating OpenAI and Claude agents"""

    def __init__(self, openai_key: str, claude_key: str):
        self.openai_agent = OpenAIAgent(openai_key)
        self.claude_agent = ClaudeAgent(claude_key)
        self.router = IntelligentRouter()
        self.handoff_protocol = HandoffProtocol()
        self.execution_history: List[Dict[str, Any]] = []

    def run(self, task: Task) -> AgentResult:
        """Execute task with automatic routing"""
        platform = self.router.route(task)
        print(f"\n{'='*60}")
        print(f"Task: {task.description}")
        print(f"Routing: {self.router.explain_routing(task)}")
        print(f"{'='*60}\n")

        if platform == Platform.OPENAI:
            return self.execute_with_openai(task)
        elif platform == Platform.CLAUDE:
            return self.execute_with_claude(task)
        else:  # HYBRID
            return self.execute_hybrid_workflow(task)

    def execute_with_openai(self, task: Task, handoff_context: Optional[Dict] = None) -> AgentResult:
        """Execute task with OpenAI agent"""
        result = self.openai_agent.handle_task(task, handoff_context)
        self._log_execution(task, result)

        # Handle handoff if needed
        if result.handoff_to:
            handoff = self.handoff_protocol.create_handoff(
                Platform.OPENAI, Platform.CLAUDE,
                result.data, "Requires system execution"
            )
            return self.execute_with_claude(task, handoff)

        return result

    def execute_with_claude(self, task: Task, handoff_context: Optional[Dict] = None) -> AgentResult:
        """Execute task with Claude agent"""
        result = self.claude_agent.handle_task(task, handoff_context)
        self._log_execution(task, result)

        # Handle handoff if needed
        if result.handoff_to:
            handoff = self.handoff_protocol.create_handoff(
                Platform.CLAUDE, Platform.OPENAI,
                result.data, "Requires validation"
            )
            return self.execute_with_openai(task, handoff)

        return result

    def execute_hybrid_workflow(self, task: Task) -> AgentResult:
        """
        Execute hybrid workflow: Plan (OpenAI) → Execute (Claude) → Verify (OpenAI)

        This pattern leverages:
        - OpenAI's orchestration for planning and verification
        - Claude's system access for execution
        """
        print("[Hybrid Workflow] Starting 3-stage workflow...")

        # Stage 1: Planning (OpenAI)
        print("\n[Stage 1/3] Planning with OpenAI...")
        plan_task = Task(
            id=f"{task.id}_plan",
            type=TaskType.ANALYSIS,
            description=f"Plan how to: {task.description}",
            context=task.context
        )
        plan_result = self.openai_agent.handle_task(plan_task)

        # Stage 2: Execution (Claude)
        print("\n[Stage 2/3] Executing with Claude...")
        exec_task = Task(
            id=f"{task.id}_exec",
            type=task.type,
            description=task.description,
            requires_system_access=task.requires_system_access,
            requires_file_operations=task.requires_file_operations,
            context={**task.context, "plan": plan_result.data}
        )
        exec_result = self.claude_agent.handle_task(exec_task)

        # Stage 3: Verification (OpenAI)
        print("\n[Stage 3/3] Verifying with OpenAI...")
        verify_task = Task(
            id=f"{task.id}_verify",
            type=TaskType.ANALYSIS,
            description=f"Verify execution of: {task.description}",
            context={"execution_result": exec_result.data}
        )
        verify_result = self.openai_agent.handle_task(verify_task)

        # Combine results
        total_time = plan_result.execution_time + exec_result.execution_time + verify_result.execution_time

        combined_result = AgentResult(
            success=all([plan_result.success, exec_result.success, verify_result.success]),
            data={
                "workflow": "hybrid",
                "plan": plan_result.data,
                "execution": exec_result.data,
                "verification": verify_result.data
            },
            platform=Platform.HYBRID,
            execution_time=total_time
        )

        self._log_execution(task, combined_result)
        return combined_result

    def _log_execution(self, task: Task, result: AgentResult):
        """Log execution for observability"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "task": task.to_dict(),
            "result": {
                "success": result.success,
                "platform": result.platform.value,
                "execution_time": result.execution_time
            }
        }
        self.execution_history.append(log_entry)

        # In production, send to monitoring system (Logfire, AgentOps, etc.)
        print(f"\n[Execution Log] {json.dumps(log_entry, indent=2)}")

    def get_metrics(self) -> Dict[str, Any]:
        """Get framework performance metrics"""
        total_executions = len(self.execution_history)
        if total_executions == 0:
            return {"message": "No executions yet"}

        successful = sum(1 for e in self.execution_history if e["result"]["success"])
        avg_time = sum(e["result"]["execution_time"] for e in self.execution_history) / total_executions

        platform_counts = {}
        for entry in self.execution_history:
            platform = entry["result"]["platform"]
            platform_counts[platform] = platform_counts.get(platform, 0) + 1

        return {
            "total_executions": total_executions,
            "success_rate": f"{(successful/total_executions)*100:.1f}%",
            "avg_execution_time": f"{avg_time:.2f}s",
            "platform_distribution": platform_counts,
            "total_handoffs": len(self.handoff_protocol.handoff_history)
        }


# Example usage
if __name__ == "__main__":
    # Initialize framework (use environment variables for API keys)
    openai_key = os.getenv("OPENAI_API_KEY", "your-openai-key")
    claude_key = os.getenv("ANTHROPIC_API_KEY", "your-claude-key")

    framework = HybridAgentFramework(openai_key, claude_key)

    # Example 1: Simple conversation (routed to OpenAI)
    task1 = Task(
        id="task_001",
        type=TaskType.CONVERSATION,
        description="Explain quantum computing to a 10-year-old"
    )
    result1 = framework.run(task1)
    print(f"\nResult 1 Success: {result1.success}")

    # Example 2: System operation (routed to Claude)
    task2 = Task(
        id="task_002",
        type=TaskType.SYSTEM_OPERATION,
        description="List all Python files in current directory",
        requires_system_access=True,
        context={"command": "ls *.py"}
    )
    result2 = framework.run(task2)
    print(f"\nResult 2 Success: {result2.success}")

    # Example 3: Multi-step workflow (hybrid)
    task3 = Task(
        id="task_003",
        type=TaskType.CODE_REVIEW,
        description="Review and refactor the authentication module",
        requires_multi_step=True,
        requires_file_operations=True,
        context={"files": ["auth.py", "user.py"]}
    )
    result3 = framework.run(task3)
    print(f"\nResult 3 Success: {result3.success}")

    # Show metrics
    print("\n" + "="*60)
    print("Framework Metrics:")
    print("="*60)
    print(json.dumps(framework.get_metrics(), indent=2))
