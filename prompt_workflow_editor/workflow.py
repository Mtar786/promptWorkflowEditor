"""Workflow loading and execution.

This module defines helper functions to load a workflow from a YAML
file and to execute its tasks sequentially.  Workflows are expected
to be dictionaries with a ``tasks`` key mapping to a list of task
definitions.  Each task definition must include an ``id`` and a
``type`` field and may include ``params`` for the task.

Outputs of tasks are stored in a context dictionary keyed by the
task ``id``.  Placeholders in subsequent tasks can reference
previous outputs by using ``{{task_id}}`` in their parameter values.
"""

from __future__ import annotations

import yaml
from typing import Any, Dict, List

from .tasks import TASK_REGISTRY


def load_workflow(path: str) -> Dict[str, Any]:
    """Load a workflow definition from a YAML file.

    Args:
      path: Path to a YAML file.

    Returns:
      A dictionary representation of the workflow.
    """

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict) or "tasks" not in data:
        raise ValueError("Workflow file must contain a top‑level 'tasks' key")
    return data


def run_workflow(workflow: Dict[str, Any]) -> str:
    """Execute the tasks in a workflow and return the final output.

    Args:
      workflow: A dictionary with at least a ``tasks`` key.

    Returns:
      The output of the final task in the workflow.

    Raises:
      KeyError: If a task type is not registered in the task registry.
    """

    tasks: List[Dict[str, Any]] = workflow.get("tasks", [])
    if not isinstance(tasks, list):
        raise ValueError("'tasks' must be a list of task definitions")

    context: Dict[str, str] = {}
    last_output: str = ""
    for task_def in tasks:
        task_id = task_def.get("id")
        task_type = task_def.get("type")
        params = task_def.get("params", {}) or {}
        if not task_id or not task_type:
            raise ValueError(f"Task definition missing 'id' or 'type': {task_def}")
        # Lookup the task implementation
        func = TASK_REGISTRY.get(task_type)
        if func is None:
            raise KeyError(f"Unknown task type: {task_type}")
        # Execute the task with parameters and current context
        result = func(params, context)
        # Store result in context under task id
        context[task_id] = result
        last_output = result
    return last_output
