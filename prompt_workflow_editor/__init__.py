"""Top‑level package for Prompt Workflow Editor.

This package contains utilities to define, run, and extend simple
prompt‑based workflows.  Workflows are defined in YAML files and
consist of a list of tasks.  Each task has an identifier, a type,
and optional parameters.  At runtime the workflow engine resolves
placeholders using the outputs of previous tasks and passes the
resulting parameters to the corresponding task function.

The module exports a registry of built‑in tasks via
``prompt_workflow_editor.tasks.TASK_REGISTRY`` and the functions
``prompt_workflow_editor.workflow.load_workflow`` and
``prompt_workflow_editor.workflow.run_workflow`` for loading and
executing workflows.

The command‑line interface is implemented in
``prompt_workflow_editor.cli``.
"""

# Expose key functions for convenience
from .workflow import load_workflow, run_workflow  # noqa: F401