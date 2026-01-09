"""
多智能体研究撰写系统 - 独立运行版本
====================================

这个版本可以独立运行，用于测试和演示多智能体协作系统。
"""

from langchain_core.messages import HumanMessage
from agent.research_writer_graph  import (
    create_research_writer_graph,
    ResearchState
)


def run_research_writer_test():
    """
    运行研究撰写系统测试
    """

    print("=" * 80)
    print("多智能体研究撰写系统 - 测试运行")
    print("=" * 80)

    # 创建 graph
    graph = create_research_writer_graph()

    # 测试用例 1：基础研究主题
    print("\n" + "=" * 80)
    print("测试用例 1：人工智能在医疗领域的应用")
    print("=" * 80)

    initial_state: ResearchState = {
        "messages": [HumanMessage(content="请帮我研究'人工智能在医疗领域的应用'")],
        "topic": "人工智能在医疗领域的应用",
        "requirements": "重点介绍辅助诊断、药物研发、个性化治疗等应用",
        "research_data": [],
        "summary": "",
        "report_draft": "",
        "feedback": "",
        "current_step": "start",
        "max_iterations": 3,
        "iteration_count": 0,
        "quality_score": 0.0,
        "needs_revision": False
    }

    # 运行 graph
    config = {"configurable": {"thread_id": "test_session_1"}}
    final_state = graph.invoke(initial_state, config)

    # 输出结果
    print("\n" + "=" * 80)
    print("最终报告")
    print("=" * 80)
    print(final_state["report_draft"])
    print("\n" + "=" * 80)
    print(f"质量评分: {final_state['quality_score']}/10")
    print(f"总迭代次数: {final_state['iteration_count']}")
    print(f"检索到的文献数量: {len(final_state['research_data'])}")
    print("=" * 80)

    # 测试用例 2：更复杂的研究主题
    print("\n\n" + "=" * 80)
    print("测试用例 2：量子计算对密码学的影响")
    print("=" * 80)

    initial_state_2: ResearchState = {
        "messages": [HumanMessage(content="请研究'量子计算对密码学的影响'")],
        "topic": "量子计算对密码学的影响",
        "requirements": "分析量子计算对现有加密算法的威胁和新型量子密码学的发展",
        "research_data": [],
        "summary": "",
        "report_draft": "",
        "feedback": "",
        "current_step": "start",
        "max_iterations": 4,
        "iteration_count": 0,
        "quality_score": 0.0,
        "needs_revision": False
    }

    config_2 = {"configurable": {"thread_id": "test_session_2"}}
    final_state_2 = graph.invoke(initial_state_2, config_2)

    print("\n" + "=" * 80)
    print("最终报告")
    print("=" * 80)
    print(final_state_2["report_draft"])
    print("\n" + "=" * 80)
    print(f"质量评分: {final_state_2['quality_score']}/10")
    print(f"总迭代次数: {final_state_2['iteration_count']}")
    print("=" * 80)


if __name__ == "__main__":
    run_research_writer_test()
