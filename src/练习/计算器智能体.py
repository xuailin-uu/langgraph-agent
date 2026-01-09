"""
LangGraph 计算器智能体 - 改进版
====================================
这是一个简单的计算器智能体示例，展示如何使用 LangGraph 构建一个能够
进行基本数学运算（加、减、乘、除）的 AI 助手。

主要功能：
- 定义 4 个独立的数学工具（加、减、乘、除）
- 创建包含对话历史和调用计数的状态
- 使用条件边决定是否调用工具
- 完整的工作流：用户 → LLM → 工具 → LLM → 用户
"""

from typing import Literal
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver


# ==================== 第一步：定义状态结构 ====================
# 自定义状态，继承 MessagesState 并添加调用计数
class CalculatorState(MessagesState):
    """智能体状态：包含对话历史和调用计数"""
    call_count: int  # LLM 调用次数


# ==================== 第二步：定义工具 ====================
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


# 将所有工具放入列表
tools = [add, subtract, multiply, divide]

# ==================== 第三步：创建工具节点 ====================
# ToolNode 是预构建的工具执行节点，会自动运行工具并返回结果
tool_node = ToolNode(tools)

# ==================== 第四步：创建并绑定 LLM ====================
# 使用 GPT-4o-mini 模型，并将工具绑定到模型
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools(tools)


# ==================== 第五步：定义节点函数 ====================
def should_continue(state: CalculatorState) -> Literal["tools", END]:
    """
    条件边函数：判断是否需要调用工具
    - 如果 LLM 返回了 tool_calls，则调用工具节点
    - 否则直接结束
    """
    messages = state["messages"]
    last_message = messages[-1]

    # 检查最后一条消息是否包含工具调用
    if last_message.tool_calls:
        return "tools"  # 继续调用工具节点

    return END  # 结束流程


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


# ==================== 第六步：构建图 ====================
# 创建状态图
workflow = StateGraph(CalculatorState)

# 设置入口点
workflow.set_entry_point("agent")

# 添加节点
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

# 添加边
# 从 agent 节点出发，根据 should_continue 函数决定下一步
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",  # 如果需要调用工具，转到 tools 节点
        END: END  # 否则结束
    }
)

# 工具执行完成后，返回 agent 节点
workflow.add_edge("tools", "agent")

# ==================== 第七步：编译并运行 ====================
# 创建内存检查点保存器（用于保存对话历史）
checkpointer = MemorySaver()

# 编译图
app = workflow.compile(checkpointer=checkpointer)

# ==================== 第八步：测试智能体 ====================
# 测试用例 1：简单加法
print("=" * 50)
print("测试用例 1：123 + 456 = ?")
print("=" * 50)
final_state = app.invoke(
    {
        "messages": [HumanMessage(content="123 加 456 等于多少？")],
        "call_count": 0
    },
    config={"configurable": {"thread_id": 1}}
)
result = final_state["messages"][-1].content
print(f"答案：{result}")
print(f"LLM 调用次数：{final_state['call_count']}\n")

# 测试用例 2：混合运算
print("=" * 50)
print("测试用例 2：(100 - 25) × 4 = ?")
print("=" * 50)
final_state = app.invoke(
    {
        "messages": [HumanMessage(content="100 减去 25，然后乘以 4，结果是多少？")],
        "call_count": 0
    },
    config={"configurable": {"thread_id": 2}}
)
result = final_state["messages"][-1].content
print(f"答案：{result}")
print(f"LLM 调用次数：{final_state['call_count']}\n")

# 测试用例 3：除法（包含多步推理）
print("=" * 50)
print("测试用例 3：100 ÷ 5 ÷ 2 = ?")
print("=" * 50)
final_state = app.invoke(
    {
        "messages": [HumanMessage(content="100 除以 5，再除以 2，等于多少？")],
        "call_count": 0
    },
    config={"configurable": {"thread_id": 3}}
)
result = final_state["messages"][-1].content
print(f"答案：{result}")
print(f"LLM 调用次数：{final_state['call_count']}\n")

# ==================== 第九步：生成可视化图 ====================
print("正在生成工作流图...")
try:
    graph_png = app.get_graph().draw_mermaid_png()
    with open("calculator_agent.png", "wb") as f:
        f.write(graph_png)
    print("✓ 工作流图已保存为 calculator_agent.png")
except Exception as e:
    print(f"⚠ 无法生成图片（需要安装 graphviz）：{e}")

print("\n" + "=" * 50)
print("程序运行完成！")
print("=" * 50)





