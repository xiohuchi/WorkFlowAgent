import os
import sys
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Windows UTF-8 兼容处理
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

OPENAI_API_KEY = "ark-2ea4cb3e-d14b-4aeb-b789-1fef75f36f5f-d3540"
OPENAI_API_BASE = "https://ark.cn-beijing.volces.com/api/coding/v3"

# ---- Step 1: 定义状态（State） ----
class WorkflowState(TypedDict):
    user_input: str
    processed_input: str
    intent: str
    retrieved_data: str
    final_response: str

# ---- Step 2: 初始化 LLM ----
llm = ChatOpenAI(
    model="doubao-seed-2.0-pro",
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_API_BASE,
    temperature=0.1,
)

# ---- Step 3: 定义各个节点函数（增加 print 输出）----

def preprocess_input(state: WorkflowState) -> dict:
    raw = state["user_input"]
    processed = raw.strip().lower()
    print(f"🔍 [preprocess] 输入: '{raw}' → 输出: '{processed}'")
    return {"processed_input": processed}

def detect_intent(state: WorkflowState) -> dict:
    from langchain_core.messages import HumanMessage
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个意图分类器。请根据用户输入判断其意图，只输出一个词：'weather'、'news' 或 'other'。"),
        ("human", "{input}")
    ])
    chain = prompt | llm
    response = chain.invoke({"input": state["processed_input"]})
    intent = response.content.strip().lower()
    if intent not in ["weather", "news"]:
        intent = "other"
    print(f"🧠 [detect_intent] 输入: '{state['processed_input']}' → 意图: '{intent}'")
    return {"intent": intent}

def retrieve_data(state: WorkflowState) -> dict:
    intent = state["intent"]
    if intent == "weather":
        data = "今天北京晴，气温5°C。"
    elif intent == "news":
        data = "今日头条：AI技术取得新突破。"
    else:
        data = "无法提供相关信息。"
    print(f"📦 [retrieve] 意图: '{intent}' → 检索数据: '{data}'")
    return {"retrieved_data": data}

def generate_response(state: WorkflowState) -> dict:
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是一个有帮助的助手，请根据提供的信息生成简洁友好的回答。"),
        ("human", "用户问题：{question}\n相关信息：{info}")
    ])
    chain = prompt | llm
    response = chain.invoke({
        "question": state["user_input"],
        "info": state["retrieved_data"]
    })
    print(f"💬 [respond] 生成最终回复: '{response.content}'")
    return {"final_response": response.content}

# ---- Step 4: 构建图 ----
workflow = StateGraph(WorkflowState)

workflow.add_node("preprocess", preprocess_input)
workflow.add_node("detect_intent", detect_intent)
workflow.add_node("retrieve", retrieve_data)
workflow.add_node("respond", generate_response)

workflow.set_entry_point("preprocess")
workflow.add_edge("preprocess", "detect_intent")
workflow.add_edge("detect_intent", "retrieve")
workflow.add_edge("retrieve", "respond")
workflow.add_edge("respond", END)

app = workflow.compile()

# ---- Step 5: 运行并观察流程 ----
if __name__ == "__main__":
    inputs = {"user_input": "今天天气怎么样？"}

    print("🚀 开始执行工作流...\n")

    # 方法1：使用 stream() 查看每一步的输出（推荐！）
    for step in app.stream(inputs):
        print("\n📌 当前步骤状态更新:")
        for k, v in step.items():
            print(f"  {k}: {v}")
        print("-" * 50)

    # 如果你只想看最终结果（可选）
    # result = app.invoke(inputs)
    # print("\n✅ 最终结果:", result["final_response"])