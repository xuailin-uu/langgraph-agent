from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph,START,END
from langgraph.checkpoint.memory import MemorySaver

from typing import TypedDict


class State(TypedDict):
    input:str

def my_node(state:dict,config:RunnableConfig):
    print("In node: ", config["configurable"]["user_id"])
    return {"results": f"Hello, {state['input']}!"}

def other_node(state:dict,):
    return state

def node_a(state: dict):
    return {"result": "This is node A"}

def node_b(state: dict):
    return {"result": "This is node B"}
def node_c(state: dict):
    return {"result": "This is node C"}
#初始化StateGraph,状态为字典
graph = StateGraph(State)
#将节点添加到图
graph.add_node("my_node",my_node)
graph.add_node("other_node", other_node)
graph.add_node("node_a", node_a)
graph.add_node("node_b", node_b)
graph.add_node("node_c", node_c)

graph.add_edge("my_node", "other_node")
graph.add_edge("other_node", "node_a")

# 条件边和条件路由函数
def routing_function(state:dict):
    return state.get("route_to_b",False)

graph.add_edge("node_b", END)
graph.add_edge("node_c", END)

#添加条件边
graph.add_conditional_edges("node_a", routing_function, {True: "node_b", False: "node_c"})
graph.add_edge(START, "my_node")

def routing_my(state:dict):
    return state.get("route_to_my",False)

# memory=MemorySaver()
# graph1=graph.compile(checkpointer=memory,interrupt_before=["node_c"])
# display(Image(graph1.get_graph().draw_png()))
#需要langGraph<0.3.0
# 编译图
app = graph.compile()

# 将生成的图片保存到文件
print("=" * 50)
print("正在生成图表图片...")
graph_png = app.get_graph().draw_mermaid_png()
file_path = "edges_case.png"
with open(file_path, "wb") as f:
    f.write(graph_png)

print(f"✓ 图片已成功保存至: {file_path}")
print(f"✓ 文件大小: {len(graph_png)} 字节")
print("=" * 50)

