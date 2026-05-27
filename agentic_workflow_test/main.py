import os
import sys
from typing import Annotated, Literal, TypedDict, List
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI

# Windows UTF-8 兼容处理
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# === 配置 ===
OPENAI_API_KEY = "ark-2ea4cb3e-d14b-4aeb-b789-1fef75f36f5f-d3540"
OPENAI_API_BASE = "https://ark.cn-beijing.volces.com/api/coding/v3"

llm = ChatOpenAI(
    model="doubao-seed-2.0-pro",
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_API_BASE,
    temperature=0.1,
)

# ================================
# 1. 定义全局状态
# ================================
class ResearchState(TypedDict):
    question: str
    plan: List[str]
    research_notes: str
    draft: str
    feedback: str
    approved: bool
    revision_count: int

# ================================
# 2. 增强版 Agent（带详细日志）
# ================================

def planner_agent(state: ResearchState):
    print("\n" + "="*50)
    print("🧠 [Planner] 接收到任务")
    print(f"  用户问题: {state['question']}")

    prompt = f"""
    用户问题：{state['question']}
    请制定一个清晰的研究计划，分3-5个具体步骤，每步说明要查什么。
    只输出步骤列表，不要解释。
    """
    response = llm.invoke(prompt)
    plan_steps = [step.strip() for step in response.content.split("\n") if step.strip()]

    print("✅ [Planner] 输出研究计划:")
    for i, step in enumerate(plan_steps, 1):
        print(f"   {i}. {step}")
    return {"plan": plan_steps}


def researcher_agent(state: ResearchState):
    print("\n" + "="*50)
    print("🔍 [Researcher] 开始执行研究")
    print("  研究计划:")
    for i, step in enumerate(state["plan"], 1):
        print(f"   {i}. {step}")

    plan_text = "\n".join(f"{i+1}. {step}" for i, step in enumerate(state["plan"]))
    prompt = f"""
    根据以下研究计划，模拟搜索并总结关键信息：
    {plan_text}
    请输出简洁的研究笔记（300字以内）。
    """
    response = llm.invoke(prompt)

    print("✅ [Researcher] 输出研究笔记:")
    print(f"   {response.content.strip()}")
    return {"research_notes": response.content}

def writer_agent(state: ResearchState):
    print("\n" + "="*50)
    print("✍️ [Writer] 开始撰写报告")
    print(f"  基于问题: {state['question']}")
    print(f"  研究笔记预览: {state['research_notes'][:100]}{'...' if len(state['research_notes']) > 100 else ''}")

    # 构造基础 prompt
    prompt = f"""
    基于以下研究笔记，为问题“{state['question']}”写一份专业、简洁的回答（200字左右）：
    {state['research_notes']}
    """

    # 如果存在反馈，则加入修改指令
    if state.get("feedback"):
        print(f"  📝 评审反馈: {state['feedback']}")
        prompt += f"\n\n请根据以下评审意见进行修改：\n{state['feedback']}\n确保回答准确、简洁、有洞察力。"

    response = llm.invoke(prompt)

    print("✅ [Writer] 输出草稿:")
    print(f"   {response.content.strip()}")
    return {"draft": response.content}

def reviewer_agent(state: ResearchState):
    print("\n" + "="*50)
    print("👀 [Reviewer] 评审当前草稿")
    print(f"  草稿内容: {state['draft']}")

    prompt = f"""
    评审以下回答是否满足：准确、简洁、有洞察力。
    如果满意，只回复"APPROVED"。
    如果不满意，请给出具体修改建议（50字以内）：

    回答：{state['draft']}
    """
    response = llm.invoke(prompt)
    review_text = response.content.strip()

    print("✅ [Reviewer] 评审结果:")
    if "APPROVED" in review_text.upper():
        print("   👍 批准通过！")
        return {"approved": True, "feedback": ""}
    else:
        print(f"   ❌ 需要修改: {review_text}")
        return {
            "approved": False,
            "feedback": review_text,
            "revision_count": state["revision_count"] + 1
        }


# ================================
# 3. 增强版路由逻辑
# ================================
def route_after_review(state: ResearchState) -> Literal["writer", "end"]:
    print("\n" + "-"*40)
    print("🚦 [Router] 决策中...")
    print(f"  当前修订次数: {state['revision_count']}")
    print(f"  是否批准: {state['approved']}")

    if state["approved"]:
        print("  → 决定: 流程结束（已批准）")
        return "end"
    elif state["revision_count"] >= 2:
        print("  → 决定: 流程结束（已达最大修订次数）")
        return "end"
    else:
        print(f"  → 决定: 返回 Writer 进行第 {state['revision_count'] + 1} 次修改")
        return "writer"


# ================================
# 4. 构建工作流（保持不变）
# ================================
workflow = StateGraph(ResearchState)
workflow.add_node("planner", planner_agent)
workflow.add_node("researcher", researcher_agent)
workflow.add_node("writer", writer_agent)
workflow.add_node("reviewer", reviewer_agent)

workflow.add_edge(START, "planner")
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "writer")
workflow.add_edge("writer", "reviewer")

workflow.add_conditional_edges(
    "reviewer",
    route_after_review,
    {"writer": "writer", "end": END}
)

app = workflow.compile()

# ================================
# 5. 运行示例
# ================================
if __name__ == "__main__":
    user_question = "AI 对医疗行业有哪些影响？"

    print("🚀 启动 Agentic Research Workflow")
    print(f"📌 用户问题: {user_question}\n")

    result = app.invoke({
        "question": user_question,
        "plan": [],
        "research_notes": "",
        "draft": "",
        "feedback": "",
        "approved": False,
        "revision_count": 0
    })

    print("\n" + "="*60)
    print("✅ 最终报告：")
    print(result["draft"])

    print(f"\n📊 执行统计:")
    print(f"  - 总修订次数: {result['revision_count']}")
    print(f"  - 是否最终批准: {'是' if result['approved'] else '否（达到最大修订次数）'}")
