"""Task implementations for the Prompt Workflow Editor.

Each task is a callable that accepts a dictionary of parameters and a
``context`` mapping containing the outputs of previously executed
tasks.  Tasks return a string result which is stored in the context
under their ``id``.  The registry ``TASK_REGISTRY`` maps task
types to callables.  To add a new task, define a function and
decorate it with ``@task(name)``.

The built‑in tasks provided here are intentionally simple: they
perform placeholder operations rather than real API calls.  Feel free
to replace these implementations with integrations to external
services (e.g. search APIs, LLMs) as needed.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Dict


# Registry mapping task type names to callables
TASK_REGISTRY: Dict[str, Callable[[Dict[str, Any], Dict[str, str]], str]] = {}


def task(name: str) -> Callable[[Callable[[Dict[str, Any], Dict[str, str]], str]], Callable[[Dict[str, Any], Dict[str, str]], str]]:
    """Decorator to register a task function under a given name."""

    def decorator(func: Callable[[Dict[str, Any], Dict[str, str]], str]) -> Callable[[Dict[str, Any], Dict[str, str]], str]:
        TASK_REGISTRY[name] = func
        return func

    return decorator


@task("research")
def research_task(params: Dict[str, Any], context: Dict[str, str]) -> str:
    """Simulate a research task.

    Accepts a ``query`` parameter and returns placeholder text.  In a
    real implementation you could call an API such as a search engine.
    """

    query = params.get("query", "")
    # Return a placeholder string.  If query is provided include it in
    # the response for demonstration purposes.
    if query:
        return f"[Research placeholder] Results for \"{query}\"."
    return "[Research placeholder] No query provided."


@task("write")
def write_task(params: Dict[str, Any], context: Dict[str, str]) -> str:
    """Simulate a writing task.

    Accepts a ``prompt`` parameter which may include placeholders
    referencing previous task outputs.  Replaces placeholders using
    the ``context`` and returns the resulting text suffixed with a
    placeholder note.
    """

    prompt_template = params.get("prompt", "")
    try:
        # Fill template using context; unknown placeholders will raise
        content = prompt_template.format(**context)
    except KeyError as exc:
        # If a placeholder is missing, include a warning but keep the
        # unresolved placeholder in the output.
        missing_key = exc.args[0]
        content = prompt_template.replace(f"{{{missing_key}}}", f"<missing {missing_key}>")
    return f"{content}\n\n[Write placeholder]"


@task("summarise")
def summarise_task(params: Dict[str, Any], context: Dict[str, str]) -> str:
    """Summarise text by selecting the first N sentences.

    Parameters:
      - ``text``: optional.  A template string referencing prior outputs.
        If omitted, uses the output of the immediately previous task.
      - ``max_sentences``: number of sentences to keep (default 3).
    """

    max_sentences = int(params.get("max_sentences", 3))
    text_template = params.get("text")
    # Determine input text: explicit template or previous output
    if text_template:
        try:
            text = text_template.format(**context)
        except KeyError as exc:
            missing_key = exc.args[0]
            text = text_template.replace(f"{{{missing_key}}}", f"<missing {missing_key}>")
    else:
        # If no text specified, use the last added value in context (if any)
        # The order of insertion into dict is preserved from Python 3.7+
        if context:
            # Grab last output value
            text = list(context.values())[-1]
        else:
            text = ""
    # Split by sentence boundaries (very naive)
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    summary = " ".join(sentences[:max_sentences]).strip()
    return summary or "[Summarise placeholder]"


@task("format")
def format_task(params: Dict[str, Any], context: Dict[str, str]) -> str:
    """Format content according to a style.

    Supported styles: ``markdown`` (default), ``plain``.  The
    ``content`` parameter may reference prior outputs.  In this
    placeholder implementation, Markdown style returns the content
    unchanged.  For other styles this function may apply simple
    transformations.
    """

    style = params.get("style", "markdown")
    content_template = params.get("content", "")
    try:
        content = content_template.format(**context)
    except KeyError as exc:
        missing_key = exc.args[0]
        content = content_template.replace(f"{{{missing_key}}}", f"<missing {missing_key}>")

    if style == "markdown":
        # For Markdown we simply return the content unchanged
        return content
    elif style == "plain":
        # Remove simple Markdown formatting (very naive)
        no_md = re.sub(r"[*_`#>]+", "", content)
        return no_md
    else:
        # Unknown style: return content with a warning
        return f"[Unknown style {style}] {content}"


@task("deploy")
def deploy_task(params: Dict[str, Any], context: Dict[str, str]) -> str:
    """Deploy content to a destination.

    The ``destination`` parameter can be:
      - ``terminal``: returns the content to be printed to stdout.
      - ``file``: writes the content to a file specified by ``path``
        (defaults to ``output.txt``) and returns a message with the path.

    The ``content`` parameter may reference prior outputs.
    """

    destination = params.get("destination", "terminal")
    content_template = params.get("content", "")
    try:
        content = content_template.format(**context)
    except KeyError as exc:
        missing_key = exc.args[0]
        content = content_template.replace(f"{{{missing_key}}}", f"<missing {missing_key}>")

    if destination == "terminal":
        # Simply return the content; the CLI will print it
        return content
    elif destination == "file":
        path = params.get("path", "output.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Output written to {path}"
    else:
        return f"[Unknown destination {destination}] {content}"
