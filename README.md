# WorkFlowAgent

Agentic workflow and LangGraph experiments. This repository contains two independent Python projects demonstrating LLM-based workflow patterns using LangGraph.

## Projects

### 1. Agentic Workflow Test (`agentic_workflow_test/`)

A multi-agent research workflow with **Planner → Researcher → Writer → Reviewer** pipeline.

**Features:**
- **Planner**: Breaks down the user question into a research plan
- **Researcher**: Simulates searches and summarizes key findings
- **Writer**: Drafts a professional answer based on research notes
- **Reviewer**: Evaluates the draft; if rejected, sends feedback back to Writer for revision
- **Routing**: Conditional routing with a max revision limit

**Run:**
```bash
cd agentic_workflow_test
uv run main.py
```

### 2. LangGraph Test (`langgraph_test/`)

A basic LangGraph workflow demonstrating intent classification and response generation.

**Pipeline:**
- **Preprocess**: Cleans user input
- **Detect Intent**: Classifies intent as `weather`, `news`, or `other`
- **Retrieve Data**: Simulates data retrieval based on intent
- **Generate Response**: Produces a friendly final answer

**Run:**
```bash
cd langgraph_test
uv run main.py
```

## Tech Stack

- Python >= 3.14
- [LangGraph](https://github.com/langchain-ai/langgraph)
- [LangChain](https://github.com/langchain-ai/langchain)
- [uv](https://docs.astral.sh/uv/) for dependency management

## Setup

```bash
# Agentic workflow
cd agentic_workflow_test
uv sync

# LangGraph test
cd langgraph_test
uv sync
```

> Both projects use the Volcano Engine (火山引擎) Ark Coding API as the LLM backend.
