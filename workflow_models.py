from typing import TypedDict, Annotated, List, Optional
import operator

class WorkflowState(TypedDict):
    """工作流状态定义（仅做类型约束，运行时请用 dict）"""
    # ---- 流程控制字段 ----
    logs: Annotated[List[str], operator.add]  # 自动累积的日志
    current_phase: str       # analyze / approve / execute / done
    risk_level: str          # low / medium / high
    approval_status: str     # pending / approved / rejected
    retry_count: int         # 执行重试计数
    error: Optional[str]

    # ---- 业务数据字段 ----
    request_id: str
    request_type: str        # procurement / expense / leave
    request_detail: str      # 原始申请描述
    amount: float
    department: str
    knowledge_context: str   # 检索到的规则上下文
    analysis_report: str     # 分析报告
    execution_result: str    # success / failed / error
    final_report: str        # 最终执行报告