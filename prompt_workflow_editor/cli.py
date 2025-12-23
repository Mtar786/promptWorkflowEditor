"""Command‑line interface for the Prompt Workflow Editor.

Provides commands to run workflows defined in YAML and to generate
template workflow files.  Use ``python -m prompt_workflow_editor.cli
COMMAND ...`` to invoke the CLI.  When the module is installed, the
entry point ``prompt‑workflow`` may also be provided depending on
packaging configuration.
"""

from __future__ import annotations

import click
import os

from .workflow import load_workflow, run_workflow


@click.group()
def cli() -> None:
    """Prompt Workflow Editor CLI."""


@cli.command()
@click.option(
    "--workflow",
    "workflow_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="Path to the workflow YAML file to execute.",
)
def run(workflow_path: str) -> None:
    """Run a workflow defined in a YAML file and print the final output."""
    try:
        workflow = load_workflow(workflow_path)
    except Exception as exc:
        click.echo(f"Error loading workflow: {exc}", err=True)
        raise SystemExit(1)
    try:
        result = run_workflow(workflow)
    except Exception as exc:
        click.echo(f"Error running workflow: {exc}", err=True)
        raise SystemExit(1)
    click.echo(result)


@cli.command()
@click.option(
    "--output",
    "output_path",
    default="workflow.yaml",
    type=click.Path(dir_okay=False),
    help="Path where the template YAML file will be written.",
)
def template(output_path: str) -> None:
    """Generate a template workflow YAML file.

    The template contains one research, write, summarise, format, and
    deploy task, demonstrating how to chain prompts using task IDs.
    """
    template_content = """# Example workflow template\n# Define a series of tasks.  Each task references the output\n# of previous tasks using the task IDs wrapped in braces.\ntasks:\n  - id: research\n    type: research\n    params:\n      query: "example topic"\n\n  - id: write\n    type: write\n    params:\n      prompt: "Write a short article about {{research}}"\n\n  - id: summarise\n    type: summarise\n    params:\n      max_sentences: 2\n      text: "{{write}}"\n\n  - id: format\n    type: format\n    params:\n      style: markdown\n      content: "{{summarise}}"\n\n  - id: deploy\n    type: deploy\n    params:\n      destination: terminal\n      content: "{{format}}"\n"""
    # Ensure directory exists
    output_dir = os.path.dirname(os.path.abspath(output_path))
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(template_content)
    click.echo(f"Workflow template written to {output_path}")


if __name__ == "__main__":
    cli()