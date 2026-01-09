"""
多智能体研究撰写系统 - LangGraph 高级示例
===========================================

这是一个进阶的 LangGraph 示例，展示了多智能体协作、高级状态管理、
循环控制、人工介入等高级特性。

系统架构（Supervisor 模式）：
    ┌─────────────┐
    │   User      │
    └──────┬──────┘
           │
           ↓
    ┌─────────────┐
    │ Supervisor  │ ← 中央调度节点，协调各代理
    └──────┬──────┘
           │
     ┌─────┼─────┬─────┬─────┐
     ↓     ↓     ↓     ↓     ↓
  Research Summarize Writer Editor End
  检索代理  汇总代理  撰写代理  校对代理  结束

关键特性：
- ✅ 多智能体协作（Supervisor 模式）
- ✅ 高级状态管理（Annotated、reducer）
- ✅ 循环和条件分支
- ✅ 质量评估和自动迭代
- ✅ 人工介入支持（feedback 字段）

注意：在 LangGraph Studio 中，持久化由平台自动处理，无需自定义 checkpointer。
"""

from typing import Literal, Annotated
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, END, START
import operator


# ==================== 高级状态管理 ====================

class ResearchState(MessagesState):
    """
    研究撰写系统的共享状态

    这个状态展示了如何定义多层状态：
    - messages: 继承自 MessagesState，自动处理消息历史
    - 研究相关的自定义字段
    - 流程控制字段
    """

    # 研究主题和要求
    topic: str  # 研究主题
    requirements: str  # 具体要求

    # 各阶段的输出（使用 Annotated 指定 reducer）
    # Annotated 允许我们控制状态如何更新
    research_data: Annotated[list[str], operator.add]  # 检索到的数据（追加）
    summary: str  # 汇总内容（覆盖）
    report_draft: str  # 报告草稿（覆盖）
    feedback: str  # 人工反馈（覆盖）

    # 流程控制
    current_step: str  # 当前步骤
    max_iterations: int  # 最大迭代次数
    iteration_count: int  # 当前迭代次数

    # 质量控制
    quality_score: float  # 报告质量评分
    needs_revision: bool  # 是否需要修订


# ==================== 工具定义 ====================

@tool
def search_literature(query: str, max_results: int = 5) -> str:
    """
    搜索相关文献和信息（模拟）
                
    Args:
        query: 搜索查询
        max_results: 最大结果数

    Returns:
        搜索结果的字符串表示
    """
    # 在实际应用中，这里会调用真实的搜索 API（如 Google Scholar、arXiv 等）
    # 这里我们模拟返回一些搜索结果

    mock_results = [
        f"文献 1: 关于'{query}'的基础研究 - 作者A, 2023\n"
        f"摘要: 这项研究探讨了{query}的核心概念和基本原理...",

        f"文献 2: '{query}'的最新进展 - 作者B, 2024\n"
        f"摘要: 研究展示了{query}在实践中的最新应用...",

        f"文献 3: '{query}'的系统性回顾 - 作者C等, 2023\n"
        f"摘要: 对过去10年关于{query}的研究进行了全面回顾...",

        f"文献 4: '{query}'的案例分析 - 作者D, 2024\n"
        f"摘要: 通过实际案例展示了{query}的应用价值...",

        f"文献 5: '{query}'的未来趋势 - 作者E, 2024\n"
        f"摘要: 探讨了{query}领域的发展方向和挑战..."
    ]

    selected = mock_results[:max_results]
    return "\n\n".join(selected)


@tool
def calculate_quality_score(text: str) -> float:
    """
    计算文本质量评分（模拟）

    Args:
        text: 待评分的文本

    Returns:
        质量评分（0-10分）
    """
    # 在实际应用中，这里可以使用更复杂的评估方法
    # 这里基于简单的启发式规则

    score = 5.0  # 基础分

    # 根据文本长度调整
    if len(text) > 500:
        score += 1.0
    if len(text) > 1000:
        score += 1.0

    # 根据结构完整性调整
    if "引言" in text or "摘要" in text:
        score += 0.5
    if "结论" in text or "总结" in text:
        score += 0.5
    if "分析" in text or "讨论" in text:
        score += 0.5

    return min(score, 10.0)


# ==================== LLM 初始化 ====================

# 创建不同角色的 LLM
researcher_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
summarizer_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.5)
writer_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.8)
editor_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
supervisor_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


# ==================== 代理节点函数 ====================

def researcher_agent(state: ResearchState):
    """
    研究代理：负责检索相关文献和信息

    这个代理会：
    1. 根据主题和要求生成搜索查询
    2. 调用搜索工具获取文献
    3. 将结果添加到 research_data
    """
    print("\n🔍 [研究代理] 开始检索文献...")

    topic = state["topic"]
    requirements = state["requirements"]

    # 生成搜索查询
    search_query = f"{topic} {requirements}"

    # 调用搜索工具
    search_results = search_literature.invoke({"query": search_query})

    # 更新状态（追加到 research_data）
    return {
        "research_data": [f"\n=== 检索 {state.get('iteration_count', 1)} ===\n{search_results}"],
        "messages": [AIMessage(content=f"已完成文献检索，找到关于'{topic}'的相关资料。")]
    }


def summarizer_agent(state: ResearchState):
    """
    汇总代理：负责汇总和提炼关键信息

    这个代理会：
    1. 读取 research_data 中的所有检索结果
    2. 提取和整理关键信息
    3. 生成结构化的摘要
    """
    print("\n📝 [汇总代理] 开始汇总信息...")

    # 获取所有检索数据
    research_data = state.get("research_data", [])

    if not research_data:
        return {
            "summary": "暂无足够的数据进行汇总。",
            "messages": [AIMessage(content="检索数据不足，无法进行有效汇总。")]
        }

    # 使用 LLM 汇总信息
    all_research = "\n".join(research_data)

    prompt = f"""请基于以下研究资料，生成一个结构化的摘要：

主题：{state['topic']}
要求：{state['requirements']}

研究资料：
{all_research}

请生成包含以下部分的摘要：
1. 研究背景
2. 主要发现
3. 关键结论
4. 研究意义

摘要应简洁明了，突出重点。
"""

    response = summarizer_llm.invoke([HumanMessage(content=prompt)])
    summary = response.content

    return {
        "summary": summary,
        "messages": [AIMessage(content=f"已完成信息汇总，生成了结构化摘要。")]
    }


def writer_agent(state: ResearchState):
    """
    撰写代理：负责撰写研究报告

    这个代理会：
    1. 基于摘要内容
    2. 按照学术报告的结构撰写完整报告
    3. 确保内容连贯、逻辑清晰
    """
    print("\n✍️  [撰写代理] 开始撰写报告...")

    summary = state.get("summary", "")
    topic = state["topic"]
    requirements = state["requirements"]

    # 使用 LLM 撰写报告
    prompt = f"""请基于以下摘要，撰写一份完整的研究报告。

主题：{topic}
要求：{requirements}

摘要：
{summary}

报告应包含以下部分：
1. 标题和摘要
2. 引言（介绍研究背景和意义）
3. 主体内容（详细阐述研究内容）
4. 分析与讨论
5. 结论与建议

要求：
- 内容专业、逻辑清晰
- 结构完整、层次分明
- 语言流畅、表达准确
- 字数不少于 800 字
"""

    response = writer_llm.invoke([HumanMessage(content=prompt)])
    draft = response.content

    # 计算质量评分
    quality_score = calculate_quality_score.invoke({"text": draft})

    return {
        "report_draft": draft,
        "quality_score": quality_score,
        "messages": [AIMessage(content=f"已完成报告撰写，质量评分：{quality_score}/10")]
    }


def editor_agent(state: ResearchState):
    """
    校对代理：负责审阅和修改报告

    这个代理会：
    1. 审阅报告草稿
    2. 检查语法、逻辑、结构
    3. 提供修改建议
    4. 支持人工反馈和迭代改进
    """
    print("\n🔎 [校对代理] 开始审阅报告...")

    draft = state.get("report_draft", "")
    feedback = state.get("feedback", "")
    iteration = state.get("iteration_count", 1)

    # 构建校对提示
    if feedback:
        prompt = f"""请根据以下反馈，对报告进行修改和完善：

原报告：
{draft}

人工反馈：
{feedback}

请修改报告以解决反馈中指出的问题。保持报告的专业性和完整性。
"""
    else:
        prompt = f"""请审阅以下研究报告，并提供修改建议：

主题：{state['topic']}

报告内容：
{draft}

请检查：
1. 语法和拼写错误
2. 逻辑结构和连贯性
3. 内容的完整性和准确性
4. 语言表达的清晰度

请提供修改后的完整版本。
"""

    response = editor_llm.invoke([HumanMessage(content=prompt)])
    revised_draft = response.content

    # 重新计算质量评分
    quality_score = calculate_quality_score.invoke({"text": revised_draft})

    # 判断是否需要进一步修订
    needs_revision = quality_score < 7.0 and iteration < state.get("max_iterations", 3)

    return {
        "report_draft": revised_draft,
        "quality_score": quality_score,
        "needs_revision": needs_revision,
        "messages": [AIMessage(content=f"已完成校对，修订后质量评分：{quality_score}/10")]
    }


def supervisor_agent(state: ResearchState):
    """
    Supervisor 节点：中央调度节点，协调各代理的工作

    这是多智能体系统的核心，负责：
    1. 评估当前进度
    2. 决定下一步调用哪个代理
    3. 控制流程循环和结束条件
    4. 管理迭代次数
    """
    print("\n🎯 [Supervisor] 评估进度并决策...")

    current_step = state.get("current_step", "start")
    iteration = state.get("iteration_count", 0)
    max_iter = state.get("max_iterations", 3)

    # 获取关键状态
    has_research = len(state.get("research_data", [])) > 0
    has_summary = bool(state.get("summary"))
    has_draft = bool(state.get("report_draft"))
    quality_score = state.get("quality_score", 0)
    needs_revision = state.get("needs_revision", False)

    # 状态机逻辑
    if current_step == "start":
        print("  → 决策：开始研究流程，调用检索代理")
        return {
            "current_step": "research",
            "messages": [AIMessage(content="开始研究撰写流程，首先进行文献检索。")]
        }

    elif current_step == "research":
        if not has_research:
            print("  → 决策：继续检索")
            return {
                "current_step": "research",
                "iteration_count": iteration + 1
            }
        else:
            print("  → 决策：检索完成，进入汇总阶段")
            return {
                "current_step": "summarize"
            }

    elif current_step == "summarize":
        if not has_summary:
            print("  → 决策：执行信息汇总")
            return {
                "current_step": "summarize"
            }
        else:
            print("  → 决策：汇总完成，进入撰写阶段")
            return {
                "current_step": "write"
            }

    elif current_step == "write":
        if not has_draft:
            print("  → 决策：撰写报告")
            return {
                "current_step": "write"
            }
        else:
            print("  → 决策：初稿完成，进入校对阶段")
            return {
                "current_step": "edit"
            }

    elif current_step == "edit":
        if needs_revision and iteration < max_iter:
            print(f"  → 决策：需要修订（质量 {quality_score}/10 < 7.0），迭代 {iteration + 1}/{max_iter}")
            return {
                "current_step": "edit",
                "iteration_count": iteration + 1
            }
        else:
            print(f"  → 决策：校对完成（质量 {quality_score}/10），流程结束")
            return {
                "current_step": "end"
            }

    else:
        print("  → 决策：流程结束")
        return {
            "current_step": "end"
        }


# ==================== 路由函数 ====================

def route_supervisor(state: ResearchState) -> Literal["researcher", "summarizer", "writer", "editor", "end"]:
    """
    根据 Supervisor 的决策路由到相应的代理节点
    """
    current_step = state.get("current_step", "start")

    routing = {
        "research": "researcher",
        "summarize": "summarizer",
        "write": "writer",
        "edit": "editor",
        "end": "end"
    }

    return routing.get(current_step, "end")


# ==================== 构建图 ====================

def create_research_writer_graph():
    """
    构建多智能体研究撰写系统的工作流图

    返回编译后的 graph 对象
    """

    # 创建状态图
    workflow = StateGraph(ResearchState)

    # 添加节点
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("researcher", researcher_agent)
    workflow.add_node("summarizer", summarizer_agent)
    workflow.add_node("writer", writer_agent)
    workflow.add_node("editor", editor_agent)

    # 设置入口点
    workflow.set_entry_point("supervisor")

    # 添加条件边（Supervisor 决定下一步）
    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "researcher": "researcher",
            "summarizer": "summarizer",
            "writer": "writer",
            "editor": "editor",
            "end": END
        }
    )

    # 各代理执行后返回 Supervisor
    workflow.add_edge("researcher", "supervisor")
    workflow.add_edge("summarizer", "supervisor")
    workflow.add_edge("writer", "supervisor")
    workflow.add_edge("editor", "supervisor")

    # 编译图（Studio 会自动处理持久化，不需要自定义 checkpointer）
    graph = workflow.compile(
        name="研究撰写多智能体系统"
    )

    return graph


# 导出 graph 供 Studio 使用
graph = create_research_writer_graph()
