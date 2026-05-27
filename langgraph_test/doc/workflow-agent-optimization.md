# LangGraph 工作流智能助手 — 全面优化方案

## Context

当前项目 `WorkFlowAgent/langgraph_test/` 是一个基于 LangGraph 的简单线性工作流，仅有 109 行的单文件 `main.py`，存在以下问题：
- API Key 硬编码（安全隐患）
- 纯线性流水线，意图检测后无条件路由
- Mock 数据，无真实 API 对接
- 无 UI，纯命令行输出
- 单文件结构，无法扩展

本次优化目标：**一次性实现 4 大改进** — 智能条件路由、可视化界面、真实 API 集成、丰富节点类型。

---

## 新项目结构

```
langgraph_test/
├── .env                    # API密钥（不提交）
├── .env.example            # 密钥模板（可提交）
├── .gitignore              # 更新：排除 .env
├── pyproject.toml          # 更新：新增依赖
├── main.py                 # 简化：CLI入口（保留快速测试能力）
├── src/
│   ├── __init__.py         # 包标记
│   ├── config.py           # 环境变量 & LLM配置
│   ├── state.py            # WorkflowState 定义
│   ├── nodes.py            # 所有图节点函数 + 路由函数
│   ├── tools.py            # @tool 包装的外部API（天气、新闻）
│   ├── graph.py            # 工作流构建器（条件路由 + checkpoint）
│   └── ui.py               # Streamlit 可视化界面
```

---

## 新工作流图设计

```
preprocess → detect_intent → [条件路由]
                                │
                 ┌──────────────┼──────────────┐
                 │              │              │
             "weather"      "news"         "other"
                 │              │              │
                 ↓              ↓              ↓
          fetch_weather    fetch_news    direct_llm_response
                 │              │              │
                 ↓              ↓              ↓
          generate_response  generate_response   END
                 │              │
                 ↓              ↓
                END            END
```

核心改进：`add_conditional_edges` 实现意图路由，不同意图走不同分支。

---

## 实现步骤（8步）

### Step 1: 环境配置
- 创建 `.env`（从 main.py 提取 API Key）
- 创建 `.env.example`（模板）
- 更新 `.gitignore`（添加 `.env`）
- 创建 `src/config.py`：用 python-dotenv 加载环境变量，`get_llm()` 工厂函数
- 更新 `pyproject.toml`：添加 `python-dotenv>=1.1.0`
- **验证**：测试环境变量加载和 LLM 连接

### Step 2: 状态定义
- 创建 `src/state.py`：扩展 WorkflowState，新增 `step_log` 字段供 UI 显示进度
- 创建 `src/__init__.py`
- **验证**：导入检查字段完整性

### Step 3: 工具实现
- 更新 `pyproject.toml`：添加 `httpx>=0.28.0`
- 创建 `src/tools.py`：
  - `get_weather(city)`：调用 wttr.in（免费，无需Key）
  - `get_news(limit)`：调用 HackerNews API（免费，无需Key）
  - 每个工具包含错误处理和中文返回
- **验证**：直接调用工具函数，确认真实 API 响应

### Step 4: 节点函数
- 创建 `src/nodes.py`：
  - `preprocess_input`：文本预处理
  - `detect_intent`：LLM意图分类
  - `route_by_intent`：条件路由函数（读取 intent 返回节点名）
  - `fetch_weather`：调用天气工具
  - `fetch_news`：调用新闻工具
  - `direct_llm_response`：LLM直接回答（"other"意图）
  - `generate_response`：LLM综合回答（weather/news意图）
- 每个节点记录 `step_log` 供 UI 显示
- **验证**：逐个调用节点函数测试

### Step 5: 图构建器
- 创建 `src/graph.py`：
  - `build_workflow()`：构建 StateGraph，添加所有节点和边
  - 关键：`add_conditional_edges("detect_intent", route_by_intent, {"weather": "fetch_weather", "news": "fetch_news", "other": "direct_llm_response"})`
  - `create_app()`：compile with InMemorySaver checkpointer
- 更新 `pyproject.toml`：添加 `langgraph-checkpoint>=4.1.0`
- **验证**：检查 Mermaid 图输出；CLI 测试三种意图路由

### Step 6: CLI 更新
- 简化 `main.py`：从新模块导入，删除硬编码 Key
- 保留 `app.stream()` 流式输出模式
- **验证**：`uv run main.py` 测试三种意图

### Step 7: Streamlit UI
- 更新 `pyproject.toml`：添加 `streamlit>=1.45.0`
- 创建 `src/ui.py`：
  - 顶部：`st.mermaid()` 显示工作流 Mermaid 图
  - 中部：`st.status()` 显示每步执行进度
  - 底部：`st.chat_input()` + `st.chat_message()` 聊天界面
  - `st.session_state.thread_id` 管理多轮对话
- **验证**：`uv run streamlit run src/ui.py` 测试完整 UI 流程

### Step 8: 收尾
- 确认所有功能正常
- 删除旧代码中不再需要的部分

---

## 关键文件路径

| 文件 | 职责 |
|------|------|
| `langgraph_test/src/config.py` | 环境变量管理 + LLM 工厂 |
| `langgraph_test/src/state.py` | 状态定义（数据契约） |
| `langgraph_test/src/tools.py` | @tool 外部 API（天气/新闻） |
| `langgraph_test/src/nodes.py` | 图节点 + 路由函数 |
| `langgraph_test/src/graph.py` | 工作流构建（条件路由核心） |
| `langgraph_test/src/ui.py` | Streamlit 可视化界面 |
| `langgraph_test/.env` | API 密钥（从 main.py 提取） |
| `langgraph_test/pyproject.toml` | 依赖声明（新增 4 个包） |

---

## 新增依赖

| 包 | 用途 |
|----|------|
| `python-dotenv>=1.1.0` | .env 文件加载 |
| `httpx>=0.28.0` | HTTP 请求（wttr.in/HackerNews） |
| `streamlit>=1.45.0` | Web UI |
| `langgraph-checkpoint>=4.1.0` | InMemorySaver 对话持久化 |

---

## 验证方法

1. **环境配置**：`python -c "from src.config import get_llm; print(get_llm().invoke('hello'))"`
2. **工具**：`python -c "from src.tools import get_weather; print(get_weather('北京'))"`
3. **CLI 全流程**：`uv run main.py` — 测试 "今天天气怎么样？"、"有什么新闻？"、"什么是AI？"
4. **Mermaid 图**：检查 `app.get_graph().draw_mermaid()` 输出包含条件分支
5. **Streamlit UI**：`uv run streamlit run src/ui.py` — 验证图显示、聊天、进度更新
6. **多轮对话**：在 UI 中连续发两条消息，验证 InMemorySaver 保持上下文
