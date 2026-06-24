# watsonx Orchestrate ADK Development Reference

## How to Use This File

You will receive this file along with a **use case description** from the user. Use the use case to determine what agents, tools, and knowledge bases are needed, then follow the structure and patterns in this reference to generate the complete solution. Your output should include:

1. `SOLUTION.md` — Overview, architecture diagram, and component descriptions
2. `import.sh` — Shell script to import everything in the correct order
3. `agents/` — YAML definitions for each agent
4. `tools/` — Python tool files, test UIs, and `requirements.txt`
5. `knowledge_bases/` — YAML definitions and supporting documents (if applicable)

All code, YAML, and scripts must follow the patterns and constraints documented below.

---

## Project Structure

```
project/
├── SOLUTION.md              # Explains the solution and architecture (ASCII diagrams)
├── import.sh                # Shell script to import all agents, tools, and KBs
├── agents/
│   └── my_agent.yaml
├── tools/
│   ├── my_tool.py
│   ├── test_ui.py            # Single Streamlit UI for testing all tools
│   └── requirements.txt
└── knowledge_bases/
    ├── my_kb.yaml
    └── docs/
        ├── file1.pdf
        └── file2.pdf
```

### SOLUTION.md

Every project must include a `SOLUTION.md` at the root. This file explains the solution and its architecture. It should contain:

1. **Overview** — What the solution does and the problem it solves
2. **Architecture Diagram** — ASCII diagram showing the relationships between agents, tools, and knowledge bases
3. **Component Descriptions** — Brief explanation of each agent, tool, and knowledge base

Example:

````markdown
# Solution: Invoice Processing

## Overview
Automates vendor invoice intake, validation, and approval routing.

## Architecture

```
                    ┌─────────────────────┐
                    │   invoice_agent      │
                    │   (orchestrator)     │
                    └──┬───────┬────────┬──┘
                       │       │        │
              ┌────────┘       │        └────────┐
              ▼                ▼                  ▼
   ┌──────────────────┐ ┌───────────┐ ┌──────────────────┐
   │ extract_invoice   │ │ validate  │ │ invoice_policies │
   │ (tool)            │ │ (tool)    │ │ (knowledge_base) │
   └──────────────────┘ └───────────┘ └──────────────────┘
```

## Components

| Component | Type | Description |
|-----------|------|-------------|
| invoice_agent | Agent | Routes invoices through extraction, validation, and approval |
| extract_invoice | Tool | Extracts vendor, amount, and line items from invoice PDF |
| validate | Tool | Checks invoice against business rules |
| invoice_policies | Knowledge Base | Company invoice approval policies and thresholds |
````

### import.sh

Every project must include an `import.sh` script at the root that imports all knowledge bases, tools, and agents in the correct order. Import order matters. Knowledge bases and tools must be imported before the agents that reference them.

Example:

```bash
#!/bin/bash
set -e

echo "=== Importing Knowledge Bases ==="
orchestrate knowledge-bases import -f knowledge_bases/invoice_policies.yaml

echo "=== Importing Tools ==="
orchestrate tools import -k python -f tools/extract_invoice.py -r tools/requirements.txt
orchestrate tools import -k python -f tools/validate.py -r tools/requirements.txt

echo "=== Importing Agents ==="
orchestrate agents import -f agents/invoice_agent.yaml

echo "=== Done ==="
```

---

## Building Agents

Agents are defined in YAML and imported via the CLI.

### YAML Template

```yaml
spec_version: v1
kind: native
name: my_agent
llm: groq/openai/gpt-oss-120b
style: default          # default | react | planner
description: "What this agent does"
instructions: "Behavioral guidance for the LLM"
tools:
  - tool_name_1
  - tool_name_2
collaborators:
  - other_agent_name
knowledge_base:
  - my_knowledge_base
```

### Key Fields

| Field | Required | Description |
|-------|----------|-------------|
| `spec_version` | Yes | Always `v1` |
| `kind` | Yes | Always `native` |
| `name` | Yes | Agent identifier (alphanumeric + underscores) |
| `llm` | Yes | Model in format `provider/developer/model-id` (e.g. `groq/openai/gpt-oss-120b`) |
| `style` | Yes | `default`, `react` (step-by-step reasoning), or `planner` (complex orchestration) |
| `description` | No | Visible in UI and to collaborator agents |
| `instructions` | No | Natural language guidance shaping behavior |
| `tools` | No | List of tool names to make available |
| `collaborators` | No | List of other agent names this agent can invoke |
| `knowledge_base` | No | List of knowledge base names |
| `hide_reasoning` | No | Boolean, hide LLM reasoning from users (default: `false`) |
| `restrictions` | No | `editable` (default) or `non_editable` |

### Guidelines (Conditional Rules)

```yaml
guidelines:
  - condition: "User asks about pricing"
    action: "Respond with the current price list"
    tool: "pricing_lookup_tool"
```

### Context Variables

```yaml
context_access_enabled: true
context_variables:
  - wxo_email_id
  - wxo_user_name
  - wxo_tenant_id
```

Reference in instructions with `{variable_name}`. Use underscores, not hyphens.

### gpt-oss-120b Authoring Rules

The `groq/openai/gpt-oss-120b` model behaves differently from standard watsonx models. Follow these rules when writing agent instructions:

**Required instruction blocks** — include these in every agent's `instructions` field:

1. **KB priority:** "Always check connected knowledge base(s) first. Prefer retrieved information over your own internal knowledge."
2. **Reasoning limits:** "Use concise reasoning. Limit yourself to a maximum of 3 reasoning steps before answering."
3. **Output budget:** "Keep answers to 4-6 sentences (150 words max). Do not repeat context."
4. **Fail-fast:** "If required inputs are missing, do not speculate. Ask for the minimum missing fields."
5. **Markdown links:** "Use correct Markdown syntax for hyperlinks: `[text](url)`."

**Do:**
- Be explicit about priorities and constraints
- Break multi-step reasoning into clear, sequential guidance
- Use natural, conversational language
- Include source citations when using knowledge bases
- Test instructions iteratively

**Don't:**
- Use vague or conflicting instructions
- Overload with multi-layered conditional logic
- Encourage exhaustive reasoning or verbosity
- Assume the model follows agent `style` settings — it ignores them

### Import Command

```bash
orchestrate agents import -f agents/my_agent.yaml
```

---

## Building Python Tools

Tools are Python functions decorated with `@tool` and imported via the CLI. **Keep tools simple**. Each tool should do one thing with basic input/output types (`str`, `int`, `float`, `bool`). **Start with hardcoded return values.** Get the tool working end-to-end first, then make it dynamic later.

### Minimal Example

```python
from ibm_watsonx_orchestrate.agent_builder.tools import tool

@tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: The city name to look up.

    Returns:
        A string describing the current weather.
    """
    return "75°F and sunny in Dallas, TX"
```

### Decorator Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Tool identifier (defaults to function name) |
| `display_name` | str | UI label |
| `description` | str | Auto-generated from docstring if omitted |

### Requirements

- **Docstrings:** Google-style with `Args:` and `Returns:` sections (mandatory)
- **Naming:** Alphanumeric + underscores only (`[a-zA-Z0-9_]`)
- **Types:** `str`, `int`, `float`, `bool`, `List`, `Dict`, `Optional`
- **Python version:** 3.12 for tool runtime
- **Filesystem:** Read-only during execution
- **Max package size:** 50MB compressed

### Import Command

```bash
orchestrate tools import -k python -f tools/my_tool.py -r tools/requirements.txt
```

Flags:
- `-k python` — tool kind (always `python` for Python tools)
- `-f` — path to the tool `.py` file (required)
- `-r` — path to `requirements.txt` (required for Python tools)
- `-p` — package root for multi-file tools (optional)

### Test UI

Every project must include a single `tools/test_ui.py` that lets you test all tools from one Streamlit app. It uses `inspect` to read each tool's parameters and dynamically renders input fields.

Example `tools/test_ui.py`:

```python
import inspect
import streamlit as st

# Import all tools here
from my_tool import get_weather

# Register all tools in this dict
TOOLS = {
    "get_weather": get_weather,
}

st.title("Tool Test UI")

tool_name = st.selectbox("Select a tool", list(TOOLS.keys()))
tool_fn = TOOLS[tool_name]

st.markdown(f"**Description:** {tool_fn.__doc__.strip().splitlines()[0]}")

# Build inputs dynamically from function signature
params = inspect.signature(tool_fn).parameters
inputs = {}
for name, param in params.items():
    annotation = param.annotation
    if annotation == int:
        inputs[name] = st.number_input(name, value=0, step=1)
    elif annotation == float:
        inputs[name] = st.number_input(name, value=0.0)
    elif annotation == bool:
        inputs[name] = st.checkbox(name)
    else:
        inputs[name] = st.text_input(name)

if st.button("Run"):
    result = tool_fn(**inputs)
    st.success(result)
```

When adding a new tool, just import it and add it to the `TOOLS` dict.

To test locally, activate your virtual environment and run:

```bash
pip install streamlit   # if not already installed
streamlit run tools/test_ui.py
```

This opens a web app at `http://localhost:8501` where you can select a tool, fill in inputs, and click Run. Add `streamlit` to your project's `requirements.txt`.

---

## Building Knowledge Bases (Built-in Milvus)

Knowledge bases upload documents and index them for agent retrieval.

### YAML Template

```yaml
spec_version: v1
kind: knowledge_base
name: my_knowledge_base
description: "What information this knowledge base contains"
documents:
  - path: docs/file1.pdf
  - path: docs/file2.pdf
vector_index:
  embeddings_model_name: ibm/slate-125m-english-rtrvr-v2
```

### Key Fields

| Field | Required | Description |
|-------|----------|-------------|
| `spec_version` | Yes | Always `v1` |
| `kind` | Yes | Always `knowledge_base` |
| `name` | Yes | Unique identifier |
| `description` | Yes | What the KB contains (used by agents for retrieval) |
| `documents` | Yes | List of `path` entries pointing to files |
| `vector_index.embeddings_model_name` | Yes | Embedding model (default: `ibm/slate-125m-english-rtrvr-v2`) |

### Document Limits

| Constraint | Limit |
|------------|-------|
| Files per batch | 20 |
| Total size | 30 MB |
| .docx, .pdf, .pptx, .xlsx | 25 MB each |
| .csv, .html, .txt | 5 MB each |

### Import Command

```bash
orchestrate knowledge-bases import -f knowledge_bases/my_kb.yaml
```

---

## CLI Quick Reference

| Action | Command |
|--------|---------|
| Import an agent | `orchestrate agents import -f <file>.yaml` |
| Import a Python tool | `orchestrate tools import -k python -f <file>.py -r requirements.txt` |
| Import a knowledge base | `orchestrate knowledge-bases import -f <file>.yaml` |
| List tools | `orchestrate tools list -v` |
| List knowledge bases | `orchestrate knowledge-bases list` |
| Remove a tool | `orchestrate tools remove -n <tool-name>` |
| Remove a knowledge base | `orchestrate knowledge-bases remove --name <kb-name>` |
| Export a tool | `orchestrate tools export -n <tool-name> -o <path>.zip` |
| Export a knowledge base | `orchestrate knowledge-bases export -n <kb-name> -o <path>.yaml` |
| Add environment (IBM Cloud) | `orchestrate env add <name> -u <url> --type ibm_iam --activate` |
| Add environment (AWS) | `orchestrate env add -n <name> -u <url> --type mcsp --activate` |
| Activate environment | `orchestrate env activate <name>` |
| Check version | `orchestrate --version` |

---

## References

- [Building Agents](https://developer.watson-orchestrate.ibm.com/agents/build_agent)
- [Creating Python Tools](https://developer.watson-orchestrate.ibm.com/tools/create_tool)
- [Building Knowledge Bases](https://developer.watson-orchestrate.ibm.com/knowledge_base/build_kb)
