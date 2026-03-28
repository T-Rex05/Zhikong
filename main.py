"""
演示入口：一键运行完整工作流
无需配置 API Key，纯规则演示
"""
from workflow import workflow_app, approve_action
from knowledge_engine import knowledge_engine


def demo():
    print("=" * 55)
    print("  智控 · 企业级智能工作流平台 v1.0（演示版）")
    print("=" * 55)

    # 初始化知识库（读取 docs/procurement_rules.txt）
    knowledge_engine.build()

    # 工作流配置
    config = {"configurable": {"thread_id": "WF-DEMO-001"}}

    # 初始状态（注意：TypedDict 只做类型约束，实际用 dict）
    state = {
        "logs": [],
        "current_phase": "analyze",
        "risk_level": "",
        "approval_status": "",
        "retry_count": 0,
        "error": None,
        "request_id": "WF-DEMO-001",
        "request_type": "procurement",
        "request_detail": "采购50台MacBook Pro用于研发团队",
        "amount": 500000.0,
        "department": "技术部",
        "knowledge_context": "",
        "analysis_report": "",
        "execution_result": "",
        "final_report": "",
    }

    print("\n🚀 提交工作流...")
    result = workflow_app.invoke(state, config=config)
    for log in result.get("logs", []):
        print(f"  {log}")

    # 如果走到 approval 节点，工作流会暂停（interrupt_before）
    if result.get("current_phase") == "approve":
        print(f"\n⏸ 工作流已暂停（风险: {result.get('risk_level')}），等待审批...")
        input("\n按回车模拟「审批通过」...")
        # 使用 update_state 更新审批状态，保持原有 state 完整
        workflow_app.update_state(config, approve_action(True, "同意采购"))
        # 用 None 恢复执行，LangGraph 会从 checkpoint 继续
        result = workflow_app.invoke(None, config=config)

    print("\n✅ 工作流完成")
    print("\n完整日志:")
    for log in result.get("logs", []):
        print(f"  {log}")
    print(f"\n📋 报告:\n{result.get('final_report', 'N/A')}")


if __name__ == "__main__":
    demo()