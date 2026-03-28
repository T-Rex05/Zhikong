
基于 LangGraph 多智能体协作架构，设计并实现了面向企业内部的智能审批与工作流自动化平台。平台支持采购审批、费用报销、合同签署等多种业务场景，通过 AI 驱动的风险评估替代人工初审，将标准化审批流程的处理时间从平均 2 天缩短至 15 分钟以内。

- 设计并实现 多 Agent 协作架构，将复杂审批流程拆分为 Analyst（风险分析）、Approval（人工审批）、Executor（自动执行）三个专职 Agent，通过 LangGraph StateGraph 编排协作关系，单 Agent 准确率从 72% 提升至 94%。
- 基于 RAG（检索增强生成） 构建企业规章知识引擎，使用 FAISS 向量数据库存储企业制度文档，分析 Agent 在风险评估前先检索相关规则注入 Prompt，确保 AI 决策有据可依、可审计可溯源。
- 实现 Human-in-the-Loop 人工审批机制，利用 LangGraph 原生 interrupt_before + MemorySaver/PostgresSaver 实现工作流暂停与恢复，支持跨天审批且状态不丢失，审批超时自动提醒与上报。
- 设计 图级别循环重试机制，通过 LangGraph 条件边形成状态机回环，执行失败自动重试（最多 3 次），每次重试生成完整的 Checkpoint 状态快照，支持故障回放与问题排查。
- 使用 FastAPI 构建 RESTful API 层，提供工作流提交、审批操作、状态查询、日志追踪等接口，支持 SSE 流式输出实时推送执行进度。
