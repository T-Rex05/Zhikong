"""
Streamlit 可视化界面 - 智控工作流平台（完整增强版）
运行方式：streamlit run app.py
核心功能：
1. 工作流提交与实时状态展示
2. 人工审批交互（Human-in-the-Loop）
3. 执行日志可视化
4. 工作流历史记录与统计
5. 参数动态调整
6. 知识库查询功能
7. CSV 数据导出
"""
import streamlit as st
import time
import uuid
from datetime import datetime
from workflow import workflow_app, approve_action
from knowledge_engine import knowledge_engine

# 页面配置
st.set_page_config(
    page_title="智控 · 企业级智能工作流平台",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化知识库
if 'knowledge_initialized' not in st.session_state:
    knowledge_engine.build()
    st.session_state.knowledge_initialized = True

# 初始化工作流历史
if 'workflow_history' not in st.session_state:
    st.session_state.workflow_history = []

# 自定义样式
st.markdown("""

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 30px;
    }
    .status-card {
        background: rgba(255,255,255,0.05);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin: 15px 0;
    }
    .log-item {
        background: rgba(0,0,0,0.2);
        padding: 10px 15px;
        border-radius: 8px;
        margin: 8px 0;
        border-left: 3px solid #34d399;
    }
    .metric-card {
        background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(168,85,247,0.1));
        padding: 20px;
        border-radius: 12px;
        text-align: center;
    }

""", unsafe_allow_html=True)

# 主标题
st.markdown("""

    🎯 智控 · 企业级智能工作流平台

        基于 LangGraph 的多 Agent 协作系统 | Human-in-the-Loop | 状态持久化


""", unsafe_allow_html=True)

# 侧边栏 - 系统配置
with st.sidebar:
    st.markdown("### ⚙️ 系统配置")

    # 使用 tabs 组织侧边栏内容
    tab1, tab2, tab3 = st.tabs(["📊 统计", "🔧 参数", "📚 知识库"])

    with tab1:
        # 工作流统计
        if 'workflow_stats' not in st.session_state:
            st.session_state.workflow_stats = {
                'total': 0,
                'success': 0,
                'pending': 0,
                'failed': 0
            }

        st.markdown("#### 今日统计")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("总请求", st.session_state.workflow_stats['total'])
            st.metric("成功", st.session_state.workflow_stats['success'])
        with col2:
            st.metric("待审批", st.session_state.workflow_stats['pending'])
            st.metric("失败", st.session_state.workflow_stats['failed'])

        # 成功率
        if st.session_state.workflow_stats['total'] > 0:
            success_rate = (st.session_state.workflow_stats['success'] /
                            st.session_state.workflow_stats['total'] * 100)
            st.progress(success_rate / 100)
            st.caption(f"成功率: {success_rate:.1f}%")

    with tab2:
        st.markdown("#### 参数调整")

        # 审批阈值调整
        st.info("💡 修改参数后需要重新提交工作流才会生效")

        approval_threshold = st.slider(
            "审批金额阈值（元）",
            min_value=1000,
            max_value=100000,
            value=5000,
            step=1000,
            help="超过此金额需要人工审批"
        )

        st.caption(f"当前设置：超过 ¥{approval_threshold:,} 需要审批")

        # 显示不同金额的处理方式
        st.markdown("**金额处理规则：**")
        st.write(f"- < ¥{approval_threshold:,}: 自动通过")
        st.write(f"- ≥ ¥{approval_threshold:,}: 需要审批")

        if st.button("💾 应用参数", use_container_width=True):
            st.session_state.approval_threshold = approval_threshold
            st.success("✅ 参数已保存")

    with tab3:
        st.markdown("#### 知识库管理")

        if st.button("🔄 重新加载", use_container_width=True):
            knowledge_engine.build()
            st.success("✅ 知识库已重新加载")

        st.caption(f"文档数量: {len(knowledge_engine.chunks)}")

        # 知识库查询功能
        st.markdown("**知识库查询：**")
        query = st.text_input("输入查询内容", placeholder="例如：采购审批流程")

        if st.button("🔍 查询", use_container_width=True):
            if query:
                result = knowledge_engine.search(query, top_k=3)
                st.text_area("查询结果", result, height=200)
            else:
                st.warning("请输入查询内容")

        # 显示知识库内容预览
        with st.expander("📄 查看文档列表"):
            for i, chunk in enumerate(knowledge_engine.chunks):
                st.markdown(f"**文档 {i + 1}**: `{chunk.source}`")
                st.caption(chunk.content[:100] + "...")
                if i >= 2:  # 只显示前3个
                    break

    st.markdown("---")
    st.markdown("#### 🔧 快速操作")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑️ 清空", use_container_width=True):
            st.session_state.workflow_history = []
            st.session_state.workflow_stats = {'total': 0, 'success': 0, 'pending': 0, 'failed': 0}
            st.rerun()

    with col_b:
        if st.button("📥 导出", use_container_width=True):
            if st.session_state.workflow_history:
                import pandas as pd

                df = pd.DataFrame(st.session_state.workflow_history)
                csv = df.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    "⬇️ 下载",
                    csv,
                    f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    "text/csv",
                    use_container_width=True
                )
            else:
                st.warning("暂无数据")

# 主界面 - 三列布局
col1, col2, col3 = st.columns([2, 2, 1.5])

# 左侧 - 工作流提交
with col1:
    st.markdown("### 📝 提交采购申请")

    # 快速金额选择（在表单外面）
    st.markdown("**💡 快速选择金额：**")
    quick_cols = st.columns(4)
    if quick_cols[0].button("¥3,000", help="低金额-自动通过", key="quick_3k"):
        st.session_state.quick_amount = 3000.0
    if quick_cols[1].button("¥8,000", help="中等金额-需审批", key="quick_8k"):
        st.session_state.quick_amount = 8000.0
    if quick_cols[2].button("¥60,000", help="高金额-需审批", key="quick_60k"):
        st.session_state.quick_amount = 60000.0
    if quick_cols[3].button("¥150,000", help="超高金额-需审批", key="quick_150k"):
        st.session_state.quick_amount = 150000.0

    with st.form("workflow_form"):
        request_type = st.selectbox(
            "申请类型",
            ["procurement", "expense", "leave"],
            format_func=lambda x: {"procurement": "采购申请", "expense": "费用报销", "leave": "请假申请"}[x]
        )

        request_detail = st.text_area(
            "申请详情",
            placeholder="例如：采购50台MacBook Pro用于研发团队",
            height=100
        )

        col_amt, col_dept = st.columns(2)
        with col_amt:
            # 使用 session_state 中的快速金额（如果有）
            default_amount = st.session_state.get('quick_amount', 50000.0)
            amount = st.number_input(
                "金额（元）",
                min_value=0.0,
                max_value=10000000.0,
                value=default_amount,
                step=1000.0
            )

        with col_dept:
            department = st.selectbox(
                "申请部门",
                ["技术部", "市场部", "财务部", "人力资源部", "运营部"]
            )

        submitted = st.form_submit_button("🚀 提交工作流", use_container_width=True, type="primary")

        if submitted:
            if not request_detail:
                st.error("❌ 请填写申请详情")
            else:
                # 生成唯一 thread_id
                thread_id = f"WF-{datetime.now().strftime('%Y%m%d%H%M%S')}-{str(uuid.uuid4())[:8]}"

                # 初始化状态
                state = {
                    "logs": [],
                    "current_phase": "analyze",
                    "risk_level": "",
                    "approval_status": "",
                    "retry_count": 0,
                    "error": None,
                    "request_id": thread_id,
                    "request_type": request_type,
                    "request_detail": request_detail,
                    "amount": amount,
                    "department": department,
                    "knowledge_context": "",
                    "analysis_report": "",
                    "execution_result": "",
                    "final_report": "",
                }

                config = {"configurable": {"thread_id": thread_id}}

                # 执行工作流（带进度条）
                progress_bar = st.progress(0)
                status_text = st.empty()

                start_time = time.time()

                try:
                    status_text.text("🔄 正在分析申请...")
                    progress_bar.progress(25)
                    time.sleep(0.3)

                    result = workflow_app.invoke(state, config=config)

                    progress_bar.progress(75)
                    status_text.text("✅ 工作流已提交")

                    end_time = time.time()
                    execution_time = end_time - start_time

                    # 保存到 session_state
                    if 'current_workflow' not in st.session_state:
                        st.session_state.current_workflow = {}

                    st.session_state.current_workflow = {
                        'thread_id': thread_id,
                        'config': config,
                        'result': result,
                        'status': 'pending' if result.get('current_phase') == 'approve' else 'running',
                        'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'execution_time': execution_time
                    }

                    # 添加到历史记录
                    st.session_state.workflow_history.append({
                        'thread_id': thread_id,
                        'type': request_type,
                        'detail': request_detail[:50] + '...' if len(request_detail) > 50 else request_detail,
                        'amount': f"¥{amount:,.0f}",
                        'department': department,
                        'status': result.get('current_phase'),
                        'risk_level': result.get('risk_level', 'N/A'),
                        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'execution_time': f"{execution_time:.2f}s"
                    })

                    # 更新统计
                    st.session_state.workflow_stats['total'] += 1
                    if result.get('current_phase') == 'approve':
                        st.session_state.workflow_stats['pending'] += 1

                    progress_bar.progress(100)
                    time.sleep(0.5)
                    progress_bar.empty()
                    status_text.empty()

                    st.success(f"✅ 工作流已提交！ID: {thread_id}")
                    time.sleep(0.5)
                    st.rerun()

                except Exception as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ 执行失败: {str(e)}")
                    st.session_state.workflow_stats['failed'] += 1

# 中间 - 工作流状态
with col2:
    st.markdown("### 📊 工作流状态")

    if 'current_workflow' in st.session_state and st.session_state.current_workflow:
        wf = st.session_state.current_workflow
        result = wf['result']

        # 状态卡片
        st.markdown(f"""

            🆔 {wf['thread_id']}
            当前阶段：{result.get('current_phase', 'N/A')}
            风险等级：{result.get('risk_level', 'N/A')}
            审批状态：{result.get('approval_status', 'N/A')}
            重试次数：{result.get('retry_count', 0)}
            申请金额：¥{result.get('amount', 0):,.0f}
            申请部门：{result.get('department', 'N/A')}

        """, unsafe_allow_html=True)

        # 显示申请详情
        with st.expander("📄 查看申请详情", expanded=False):
            st.write(f"**申请类型：** {result.get('request_type', 'N/A')}")
            st.write(f"**申请内容：** {result.get('request_detail', 'N/A')}")
            if result.get('knowledge_context'):
                st.write("**知识库检索结果：**")
                st.text(result.get('knowledge_context', ''))
            if result.get('analysis_report'):
                st.write(f"**分析报告：** {result.get('analysis_report', '')}")

        # 人工审批区域（修复显示逻辑）
        # 只要当前阶段是 approve，就显示审批按钮
        if result.get('current_phase') == 'approve':
            st.markdown("#### 🔔 等待人工审批")
            st.warning(f"⚠️ 风险等级：{result.get('risk_level')} | 金额：¥{result.get('amount')}")

            # 审批意见输入
            approval_comment = st.text_input(
                "审批意见（可选）",
                placeholder="请输入审批意见...",
                key="approval_comment_input"
            )

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("✅ 批准", use_container_width=True, type="primary", key="approve_btn"):
                    with st.spinner("处理中..."):
                        try:
                            # 更新审批状态
                            workflow_app.update_state(wf['config'],
                                                      approve_action(True, approval_comment or "同意采购"))
                            # 恢复执行
                            result = workflow_app.invoke(None, config=wf['config'])
                            st.session_state.current_workflow['result'] = result
                            st.session_state.current_workflow['status'] = 'completed'
                            st.session_state.workflow_stats['pending'] -= 1
                            st.session_state.workflow_stats['success'] += 1
                            st.success("✅ 已批准，工作流继续执行")
                            time.sleep(0.5)
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ 操作失败: {str(e)}")

            with col_b:
                if st.button("❌ 驳回", use_container_width=True, key="reject_btn"):
                    with st.spinner("处理中..."):
                        try:
                            workflow_app.update_state(wf['config'],
                                                      approve_action(False, approval_comment or "金额超预算"))
                            result = workflow_app.invoke(None, config=wf['config'])
                            st.session_state.current_workflow['result'] = result
                            st.session_state.current_workflow['status'] = 'rejected'
                            st.session_state.workflow_stats['pending'] -= 1
                            st.session_state.workflow_stats['failed'] += 1
                            st.warning("❌ 已驳回")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ 操作失败: {str(e)}")

        # 执行日志
        st.markdown("#### 📋 执行日志")
        logs = result.get('logs', [])
        if logs:
            for log in logs:
                st.markdown(f'{log}', unsafe_allow_html=True)
        else:
            st.info("暂无日志")

        # 最终报告
        if result.get('final_report'):
            st.markdown("#### 📄 执行报告")
            st.code(result['final_report'], language="text")

        # 刷新按钮
        if st.button("🔄 刷新状态", use_container_width=True):
            try:
                snapshot = workflow_app.get_state(wf['config'])
                st.session_state.current_workflow['result'] = snapshot.values
                st.rerun()
            except Exception as e:
                st.error(f"刷新失败: {str(e)}")
    else:
        st.info("👈 请先提交工作流申请")

# 右侧 - LangGraph 可视化
with col3:
    st.markdown("### 🔍 LangGraph 节点")

    # 节点状态可视化
    nodes = [
        ("START", "🎬", "开始"),
        ("analyst", "🔍", "分析"),
        ("approval", "✋", "审批"),
        ("executor", "⚙️", "执行"),
        ("monitor", "📊", "监控"),
        ("END", "🏁", "结束")
    ]

    if 'current_workflow' in st.session_state and st.session_state.current_workflow:
        current_phase = st.session_state.current_workflow['result'].get('current_phase', '')

        for node_id, icon, name in nodes:
            # 判断节点状态
            if node_id == "START":
                status = "✅"
                color = "#34d399"
            elif node_id == "analyst" and current_phase in ["approve", "execute", "done"]:
                status = "✅"
                color = "#34d399"
            elif node_id == "approval" and current_phase in ["execute", "done"]:
                status = "✅"
                color = "#34d399"
            elif node_id == "approval" and current_phase == "approve":
                status = "⏸️"
                color = "#fbbf24"
            elif node_id == "executor" and current_phase == "done":
                status = "✅"
                color = "#34d399"
            elif node_id == "monitor" and current_phase == "done":
                status = "✅"
                color = "#34d399"
            elif node_id == "END" and current_phase == "done":
                status = "✅"
                color = "#34d399"
            else:
                status = "⚪"
                color = "#64748b"

            st.markdown(f"""


                    {icon}

                        {name}
                        {status}



            """, unsafe_allow_html=True)
    else:
        for node_id, icon, name in nodes:
            st.markdown(f"""


                    {icon}

                        {name}
                        ⚪



            """, unsafe_allow_html=True)

# 底部 - 核心亮点说明
st.markdown("---")
st.markdown("### 💡 核心技术亮点")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""

        🔄
        状态持久化

            MemorySaver 实现工作流中断恢复


    """, unsafe_allow_html=True)

with col2:
    st.markdown("""

        ✋
        Human-in-Loop

            interrupt_before人工审批暂停


    """, unsafe_allow_html=True)

with col3:
    st.markdown("""

        🔁
        自动重试

            条件边路由失败自动重试


    """, unsafe_allow_html=True)

with col4:
    st.markdown("""

        📊
        RAG 驱动

            知识库检索规则驱动决策


    """, unsafe_allow_html=True)