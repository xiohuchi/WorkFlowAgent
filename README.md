# WorkFlowAgent

基于 LangGraph 的 Agentic 工作流实验项目，包含两个独立的 Python 项目，演示了不同的 LLM 工作流模式。

## 项目结构

### 1. Agentic Workflow 测试 (`agentic_workflow_test/` )

多智能体研究工作流，流程为：**规划 → 研究 → 撰写 → 评审**。

**功能特性：**
- **Planner（规划）**：将用户问题分解为研究计划
- **Researcher（研究）**：模拟搜索并总结关键信息
- **Writer（撰写）**：基于研究笔记起草专业回答
- **Reviewer（评审）**：评估草稿质量，若未通过则返回 Writer 修改
- **路由**：支持条件路由，最多修改 2 次

**运行方式：**
```bash
cd agentic_workflow_test
uv run main.py
```

### 2. LangGraph 测试 (`langgraph_test/`)

基础的 LangGraph 工作流，演示意图识别与回复生成。

**流程：**
- **预处理**：清理用户输入
- **意图识别**：将意图分类为 `weather`、`news` 或 `other`
- **数据检索**：根据意图模拟数据检索
- **生成回复**：生成友好的最终回答

**运行方式：**
```bash
cd langgraph_test
uv run main.py
```

## 技术栈

- Python >= 3.14
- [LangGraph](https://github.com/langchain-ai/langgraph)
- [LangChain](https://github.com/langchain-ai/langchain)
- [uv](https://docs.astral.sh/uv/) 包管理工具

## 环境准备

```bash
# 安装 Agentic workflow 依赖
cd agentic_workflow_test
uv sync

# 安装 LangGraph 测试依赖
cd langgraph_test
uv sync
```

> 两个项目均使用火山引擎 Ark Coding API 作为 LLM 后端。
