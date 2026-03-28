"""
LangGraph 工作流编排（核心）
- 包含所有 Agent 实现（analyst/approval/executor）
- 无需额外导入 agents 包
"""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from workflow_models import WorkflowState
from knowledge_engine import knowledge_engine
from config import MAX_RETRY, AUTO_APPROVE_THRESHOLD
import random


# ========== Agents 实现（内联在同一文件）==========

def analyst_node(state):
    """分析 Agent：基于金额阈值做风险分级（无需 LLM）"""
    amount = float(state["amount"])
    context = knowledge_engine.search(
        f"{state['request_type']} {state['request_detail']} 金额{amount}元"
    )
    # 风险分级规则
    if amount < 5000:
        risk = "low"
    elif amount <= 50000:
        risk = "medium"
    else:
        risk = "high"
    need_approval = amount > AUTO_APPROVE_THRESHOLD
    reason = "按金额阈值进行风险分级（演示版，可替换为 LLM+RAG 推理）"
    return {
        "risk_level": risk,
        "knowledge_context": context,
        "analysis_report": f"风险: {risk} | {reason}",
        "current_phase": "approve" if need_approval else "execute",
        "logs": [f"[分析Agent] 风险: {risk} | {'需审批' if need_approval else '自动通过'}"]
    }


def approval_node(state):
    """审批 Agent：设置等待审批状态"""
    return {
        "approval_status": "pending",
        "logs": ["[审批Agent] 工单已提交，等待人工处理"]
    }


def approve_action(approved: bool, comment: str = ""):
    """审批动作：外部调用此方法完成人工审批"""
    if approved:
        return {
            "approval_status": "approved",
            "current_phase": "execute",
            "logs": [f"[审批Agent] ✅ 已批准 {f'备注:{comment}' if comment else ''}"]
        }
    return {
        "approval_status": "rejected",
        "current_phase": "done",
        "logs": [f"[审批Agent] ❌ 已驳回 原因:{comment}"]
    }


def executor_node(state):
    """执行 Agent：模拟业务执行，带自动重试"""
    retry = int(state.get("retry_count", 0))
    try:
        # 模拟：第3次必定成功，或 60% 概率成功
        success = retry + 1 >= 3 or random.random() > 0.4
        if success:
            report = (
                "执行报告(演示版)\n"
                f"- 事项: {state['request_detail']}\n"
                f"- 金额: ¥{state['amount']}\n"
                "- 状态: 已完成"
            )
            return {
                "execution_result": "success",
                "final_report": report,
                "current_phase": "done",
                "logs": [f"[执行Agent] ✅ 第{retry+1}次成功"],
            }
        return {
            "execution_result": "failed",
            "retry_count": retry + 1,
            "logs": [f"[执行Agent] ⚠ 第{retry+1}次失败，准备重试"],
        }
    except Exception as e:
        return {
            "execution_result": "error",
            "retry_count": retry + 1,
            "error": str(e),
            "logs": [f"[执行Agent] ❌ 异常: {e}"],
        }


def monitor_node(state):
    """监控节点：流程结束汇总"""
    status = "成功" if state.get("execution_result") == "success" else "失败"
    return {
        "current_phase": "done",
        "logs": [f"[监控] 流程结束 | 状态:{status} | 重试:{state.get('retry_count', 0)}次"]
    }


# ========== 路由函数 ==========

def route_after_analysis(state):
    """分析后路由"""
    return "executor" if state.get("current_phase") == "execute" else "approval"


def route_after_approval(state):
    """审批后路由"""
    return "executor" if state.get("approval_status") == "approved" else "monitor"


def route_after_execution(state):
    """执行后路由：成功或超次数结束，否则重试"""
    if state.get("execution_result") == "success":
        return "monitor"
    if state.get("retry_count", 0) >= MAX_RETRY:
        return "monitor"
    return "executor"


# ========== 工作流构建 ==========

def build_workflow():
    graph = StateGraph(WorkflowState)
    # 注册节点
    graph.add_node("analyst", analyst_node)
    graph.add_node("approval", approval_node)
    graph.add_node("executor", executor_node)
    graph.add_node("monitor", monitor_node)
    # 构建边
    graph.add_edge(START, "analyst")
    graph.add_conditional_edges("analyst", route_after_analysis)
    graph.add_conditional_edges("approval", route_after_approval)
    graph.add_conditional_edges("executor", route_after_execution)
    graph.add_edge("monitor", END)
    # 编译：在 approval 节点前暂停，等待人工审批
    memory = MemorySaver()
    return graph.compile(checkpointer=memory, interrupt_before=["approval"])


# 全局工作流实例
workflow_app = build_workflow()