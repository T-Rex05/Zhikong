"""
FastAPI 接口层（可选）
运行: uvicorn api:app --reload --port 8000
"""
from fastapi import FastAPI
from pydantic import BaseModel
from workflow import workflow_app

app = FastAPI(title="zhikong-platform")


class SubmitRequest(BaseModel):
    thread_id: str
    request_type: str
    request_detail: str
    amount: float
    department: str = ""


@app.post("/workflow/submit")
def submit(req: SubmitRequest):
    """提交工作流"""
    config = {"configurable": {"thread_id": req.thread_id}}
    state = {
        "logs": [],
        "current_phase": "analyze",
        "risk_level": "",
        "approval_status": "",
        "retry_count": 0,
        "error": None,
        "request_id": req.thread_id,
        "request_type": req.request_type,
        "request_detail": req.request_detail,
        "amount": req.amount,
        "department": req.department,
        "knowledge_context": "",
        "analysis_report": "",
        "execution_result": "",
        "final_report": "",
    }
    result = workflow_app.invoke(state, config=config)
    return {"status": "success", "data": result}