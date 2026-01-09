"""
LangGraph 计算器智能体 - Studio 版本
====================================
此文件用于在 LangSmith Studio 中查看和测试计算器智能体。

主要特点：
- 导出 graph 对象供 Studio 使用
- 移除了直接运行的测试代码
- 保留了完整的工具定义和工作流
"""

from typing import Literal
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, END
from langgraph.prebuilt import ToolNode


# ==================== 定义状态结构 ====================
class CalculatorState(MessagesState):
    """智能体状态：包含对话历史和调用计数"""
    call_count: int  # LLM 调用次数


# ==================== 定义工具 ====================
@tool
def add(a: float, b: float) -> str:
    """加法运算：计算两个数的和"""
    result = a + b
    return f"{a} + {b} = {result}"


@tool
def subtract(a: float, b: float) -> str:
    """减法运算：计算两个数的差"""
    result = a - b
    return f"{a} - {b} = {result}"


@tool
def multiply(a: float, b: float) -> str:
    """乘法运算：计算两个数的积"""
    result = a * b
    return f"{a} × {b} = {result}"


@tool
def divide(a: float, b: float) -> str:
    """除法运算：计算两个数的商"""
    if b == 0:
        return "错误：除数不能为零！"
    result = a / b
    return f"{a} ÷ {b} = {result}"


# 工具列表
tools = [add, subtract, multiply, divide]

# 创建工具节点
tool_node = ToolNode(tools)

# 创建并绑定 LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools(tools)


# ==================== 定义节点函数 ====================
def should_continue(state: CalculatorState) -> Literal["tools", END]:
    """
    条件边函数：判断是否需要调用工具
    """
    messages = state["messages"]
    last_message = messages[-1]

    if last_message.tool_calls:
        return "tools"

    return END


def call_model(state: CalculatorState):
    """
    Agent 节点函数：调用 LLM 进行推理
    """
    messages = state["messages"]
    response = llm.invoke(messages)

    # 增加调用计数
    new_count = state.get("call_count", 0) + 1

    return {
        "messages": [response],
        "call_count": new_count
    }


# ==================== 构建图 ====================
workflow = StateGraph(CalculatorState)

# 设置入口点
workflow.set_entry_point("agent")

# 添加节点
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

# 添加条件边
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)

# 工具执行完成后返回 agent
workflow.add_edge("tools", "agent")

# 编译图（导出给 Studio 使用）
graph = workflow.compile(name="计算器智能体")
