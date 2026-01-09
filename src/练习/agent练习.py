from typing import Literal
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END,StateGraph,MessagesState
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
import asyncio
@tool
def search(query:str):
    "模拟一个搜索工具"
    if "上海" in query.lower() or "Shanghai" in query.lower():
        return "现在30度，有雾."
    return "现在是35度，阳光明媚。"

#将工具放进工具列表

tools=[search]

#创建工具节点
tool_node=ToolNode(tools)
model=ChatOpenAI(model="gpt-4o-mini",temperature=0,).bind_tools(tools)

#定义函数决定是否继续执行
def should_continue(state:MessagesState)->Literal[END,"tools"]:
    messages=state["messages"]
    last_message=messages[-1]
    if last_message.tool_calls:
        return "tools"
    return END

#定义调用模型的函数
def call_model(state:MessagesState):
    messages=state["messages"]
    response=model.invoke(messages)
    return {"messages":[response]}

#用状态初始化图

workflow=StateGraph(MessagesState)
workflow.add_node("agent",call_model)
workflow.add_node("tools",tool_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent",should_continue)

workflow.add_edge("tools","agent")
checkpointer=MemorySaver()
app=workflow.compile(checkpointer=checkpointer)

final_state=app.invoke({"messages":[HumanMessage(content="上海的天气怎么样？")]}  , config={"configurable": {"thread_id": 42}}
)

result = final_state["messages"][-1].content
print(result)
# 将生成的图片保存到文件
graph_png = app.get_graph().draw_mermaid_png()
with open("langgraph_hello1.png", "wb") as f:
    f.write(graph_png)