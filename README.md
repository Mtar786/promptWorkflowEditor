# Prompt Workflow Editor

The **Prompt Workflow Editor** is a command‑line tool for creating and
executing chained prompting workflows.  It allows you to define a
sequence of tasks—such as research, writing, summarization, formatting
and deployment—and execute them one after another.  Each task takes
the output of the previous step as input, enabling complex multi‑stage
processes to be broken down into simpler prompts.

This design draws inspiration from **prompt chaining**, a technique
used to solve complex problems by splitting them into subtasks and
applying a series of prompts【395004525518159†L215-L223】.  Prompt chains
transform or further process the responses from earlier prompts until
the desired outcome is achieved【395004525518159†L215-L223】.  Chaining
prompts improves transparency and controllability: you can debug
individual steps and understand how the final answer is produced【395004525518159†L220-L223】.

## Features

* **Define workflows in YAML** – Describe each step in a simple YAML
  file.  A task includes a ``type`` (e.g. `research`, `write`,
  `summarise`, `format`, `deploy`), a ``prompt`` or other
  parameters, and optional inputs from previous tasks.  See the
  example below.
* **Built‑in tasks** – The editor comes with built‑in functions for
  researching a topic (returns placeholder search results), writing
  content, summarising text, formatting output, and deploying to a
  file or terminal.  You can add your own tasks by editing
  `tasks.py`.
* **Execute workflows** – Run a workflow from the command line.
  Outputs from one task are passed to the next.  At the end of the
  workflow the final result is printed or saved.
* **Generate templates** – Quickly scaffold a new workflow YAML file.

## Installation

1. Clone this repository and optionally create a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

The tool depends on `click` for the CLI and `PyYAML` for parsing
workflow files.

## Usage

### Creating a workflow

Workflows are defined in YAML.  Each task has a unique identifier,
a ``type`` that maps to a built‑in function, and optional
parameters.  A ``prompt`` can include placeholders such as
``{{prev_output}}`` which will be replaced with the result of the
previous task.

Example workflow file (`marketing_workflow.yaml`):

```yaml
tasks:
  - id: research
    type: research
    params:
      query: "quantum cryptography"

  - id: write
    type: write
    params:
      prompt: "Write a blog post summarising the key points: {{research}}"

  - id: summarise
    type: summarise
    params:
      max_sentences: 2
      text: "{{write}}"

  - id: format
    type: format
    params:
      style: markdown
      content: "{{summarise}}"

  - id: deploy
    type: deploy
    params:
      destination: terminal
      content: "{{format}}"
```

This workflow searches for information on quantum cryptography, writes
a blog post about it, summarises the post to two sentences, formats
the result in Markdown, and prints it to the terminal.

### Running a workflow

Execute a workflow with the CLI:

```bash
python -m prompt_workflow_editor.cli run --workflow marketing_workflow.yaml
```

You will see the output of each step printed to the console.  If the
final step writes to a file, the CLI will show the path.

### Generating a workflow template

To generate a starter YAML file:

```bash
python -m prompt_workflow_editor.cli template --output my_workflow.yaml
```

## Extending tasks

All built‑in tasks are defined in `prompt_workflow_editor/tasks.py`.
You can add new types by implementing a function that accepts
parameters and returns a string.  Then update the ``TASK_REGISTRY``
dictionary to register the new task.

## Limitations and future work

The built‑in tasks are intentionally simple.  The ``research`` task
does not perform real web searches; it returns placeholder text to
avoid network dependencies.  The ``write`` and ``summarise`` tasks use
rudimentary heuristics.  To integrate external APIs or LLMs you can
replace these implementations with calls to your own services.  A
graphical UI could make workflow editing easier, and support for
branches and loops would enable more complex workflows.

## References

* **Prompt chaining** – Prompt chaining splits complex tasks into
  subtasks and applies a series of prompts that transform or refine
  the output until a final result is reached【395004525518159†L215-L223】.
  Chaining improves transparency and controllability, making it
  easier to debug and tune each step【395004525518159†L220-L223】.