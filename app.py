import io
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="PLC COE Data & Digital Analyst",
    page_icon="📊",
    layout="wide",
)


BRAND_BLUE = "#155EEF"
BRAND_CYAN = "#0891B2"
BRAND_GREEN = "#0F8F61"
BRAND_AMBER = "#B76E00"
BRAND_RED = "#C2410C"


st.markdown(
    """
    <style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    .hero {
        padding: 1.6rem 1.8rem;
        border-radius: 18px;
        background: linear-gradient(135deg, #071536 0%, #0e5b78 70%, #097e76 100%);
        color: #fff;
        margin-bottom: 1.2rem;
    }
    .hero h1 {font-size: 2.15rem; margin-bottom: .4rem;}
    .hero p {color: #dbeafe; margin: .2rem 0;}
    .chip {
        display: inline-block;
        padding: .25rem .55rem;
        margin: .35rem .3rem .1rem 0;
        border: 1px solid rgba(255,255,255,.25);
        border-radius: 999px;
        background: rgba(255,255,255,.1);
        color: #fff;
        font-size: .8rem;
    }
    .section-note {
        padding: .85rem 1rem;
        border-left: 4px solid #155EEF;
        border-radius: 12px;
        background: #eef4ff;
        color: #243b66;
        margin: .8rem 0 1rem;
    }
    .small-muted {color:#667085; font-size:.86rem;}
    div[data-testid="stMetricValue"] {font-size: 1.95rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def build_demo_data(seed: int = 26) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    regions = ["华东", "华南", "华北", "西部"]
    suppliers = ["供应商A", "供应商B", "供应商C", "供应商D", "供应商E", "供应商F", "供应商G", "供应商H"]
    categories = ["核心物料", "活动物料", "慢动SKU", "常规补货"]
    issue_types = ["正常", "交付延迟", "库存积压", "异常复发", "入库排程"]
    start = datetime(2026, 1, 1)
    rows = []

    for i in range(920):
        region = rng.choice(regions, p=[0.34, 0.28, 0.2, 0.18])
        supplier = rng.choice(suppliers)
        category = rng.choice(categories, p=[0.42, 0.22, 0.18, 0.18])
        plan_date = start + timedelta(days=int(rng.integers(0, 181)))

        base_delay = {
            "华东": 1.2,
            "华南": .6,
            "华北": .3,
            "西部": 1.5,
        }[region]
        category_delay = {"核心物料": 0, "活动物料": 1.2, "慢动SKU": .5, "常规补货": .3}[category]
        supplier_risk = 1.2 if supplier in ["供应商A", "供应商F", "供应商H"] else 0
        delay_days = max(0, int(rng.normal(base_delay + category_delay + supplier_risk, 2.1)))
        actual_date = plan_date + timedelta(days=delay_days)
        is_on_time = int(delay_days <= 0)

        inventory_days = max(18, rng.normal(42, 10))
        if category == "慢动SKU":
            inventory_days += rng.normal(18, 8)
        if region == "西部":
            inventory_days += rng.normal(5, 4)

        issue = "正常"
        if delay_days > 0:
            issue = rng.choice(["交付延迟", "入库排程"], p=[0.75, 0.25])
        if inventory_days > 55:
            issue = rng.choice(["库存积压", issue], p=[0.7, 0.3])
        if rng.random() < .08:
            issue = "异常复发"

        ticket_closed = int(rng.random() < (0.9 if issue == "正常" else 0.76))
        rows.append(
            {
                "order_id": f"PO{20260000 + i}",
                "region": region,
                "supplier": supplier,
                "category": category,
                "plan_arrival_date": plan_date.date(),
                "actual_arrival_date": actual_date.date(),
                "delay_days": delay_days,
                "is_on_time": is_on_time,
                "inventory_days": round(inventory_days, 1),
                "issue_type": issue,
                "ticket_closed": ticket_closed,
                "order_amount": round(float(rng.normal(85000, 36000)), 2),
            }
        )

    return pd.DataFrame(rows)


def load_data() -> pd.DataFrame:
    uploaded = st.sidebar.file_uploader("上传供应链明细 CSV（可选）", type=["csv"])
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            required = {"region", "supplier", "category", "delay_days", "is_on_time", "inventory_days", "issue_type", "ticket_closed"}
            if not required.issubset(set(df.columns)):
                st.sidebar.warning("CSV 字段不完整，已切回内置脱敏模拟数据。")
                return build_demo_data()
            return df
        except Exception:
            st.sidebar.warning("CSV 读取失败，已切回内置脱敏模拟数据。")
            return build_demo_data()
    return build_demo_data()


def metric_delta(value: float, target: float, higher_better: bool = True, unit: str = "") -> str:
    diff = value - target
    sign = "+" if diff >= 0 else ""
    if higher_better:
        return f"{sign}{diff:.1f}{unit} vs Target"
    return f"{sign}{diff:.1f}{unit} vs Target"


def issue_color(issue: str) -> str:
    return {
        "正常": BRAND_GREEN,
        "交付延迟": BRAND_AMBER,
        "库存积压": BRAND_RED,
        "异常复发": "#7C3AED",
        "入库排程": BRAND_CYAN,
    }.get(issue, BRAND_BLUE)


df_raw = load_data()

st.markdown(
    """
    <div class="hero">
      <h1>PLC COE Data & Digital Analyst｜供应链数据与数字化驾驶舱</h1>
      <p>把分散的 ERP、库存、异常工单与人工台账整合为单一数据源，搭建 KPI 看板、自动化预警和 AI 分析助手。</p>
      <span class="chip">Power BI 思维</span>
      <span class="chip">SQL / DAX 口径</span>
      <span class="chip">RPA / Power Automate</span>
      <span class="chip">MECE + 5Why</span>
      <span class="chip">AI Copilot Prompt</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.title("控制台")
regions = ["全部"] + sorted(df_raw["region"].dropna().unique().tolist())
categories = ["全部"] + sorted(df_raw["category"].dropna().unique().tolist())
suppliers = ["全部"] + sorted(df_raw["supplier"].dropna().unique().tolist())

region = st.sidebar.selectbox("区域", regions)
category = st.sidebar.selectbox("品类", categories)
supplier = st.sidebar.selectbox("供应商", suppliers)
target_otd = st.sidebar.slider("OTD 目标", 85, 99, 95, 1)
target_inventory = st.sidebar.slider("库存周转目标（天）", 30, 70, 42, 1)

df = df_raw.copy()
if region != "全部":
    df = df[df["region"] == region]
if category != "全部":
    df = df[df["category"] == category]
if supplier != "全部":
    df = df[df["supplier"] == supplier]

tab1, tab2, tab3, tab4, tab5 = st.tabs(["KPI驾驶舱", "异常拆解", "自动化方案", "AI助手", "项目说明"])

with tab1:
    st.subheader("01｜供应链 KPI 总览")
    st.markdown(
        '<div class="section-note">结论先行：当前主要风险集中在 OTD 未达标供应商、慢动 SKU 库存周转偏高，以及异常工单复发。看板支持按区域、品类、供应商快速定位问题来源。</div>',
        unsafe_allow_html=True,
    )

    otd = df["is_on_time"].mean() * 100 if len(df) else 0
    inv = df["inventory_days"].mean() if len(df) else 0
    close_rate = df["ticket_closed"].mean() * 100 if len(df) else 0
    auto_hours = 34

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("OTD 准时交付率", f"{otd:.1f}%", metric_delta(otd, target_otd, True, "pct"))
    c2.metric("库存周转天数", f"{inv:.1f}", metric_delta(inv, target_inventory, False, "天"))
    c3.metric("异常工单关闭率", f"{close_rate:.1f}%", "目标 ≥ 85%")
    c4.metric("自动化节省工时", f"{auto_hours}h/月", "日报流程优化")

    left, right = st.columns([1.25, .75])
    with left:
        st.markdown("#### 区域 / 供应商异常贡献")
        issue_df = df[df["issue_type"] != "正常"]
        group_key = "supplier" if supplier == "全部" else "category"
        risk = (
            issue_df.groupby(group_key, as_index=False)
            .agg(exception_cnt=("order_id", "count"), avg_delay=("delay_days", "mean"), avg_inventory=("inventory_days", "mean"))
            .sort_values("exception_cnt", ascending=False)
            .head(8)
        )
        fig = px.bar(
            risk,
            x="exception_cnt",
            y=group_key,
            orientation="h",
            color="avg_delay",
            color_continuous_scale=["#0891B2", "#B76E00", "#C2410C"],
            labels={"exception_cnt": "异常订单数", group_key: "维度", "avg_delay": "平均延迟"},
        )
        fig.update_layout(height=390, margin=dict(l=10, r=10, t=20, b=10), yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### 异常类型结构")
        issue_share = df["issue_type"].value_counts().reset_index()
        issue_share.columns = ["issue_type", "cnt"]
        fig = px.pie(
            issue_share,
            values="cnt",
            names="issue_type",
            hole=.58,
            color="issue_type",
            color_discrete_map={x: issue_color(x) for x in issue_share["issue_type"]},
        )
        fig.update_layout(height=390, margin=dict(l=10, r=10, t=20, b=10), legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 高风险订单清单")
    risk_rows = df[(df["issue_type"] != "正常") | (df["delay_days"] > 2) | (df["inventory_days"] > target_inventory + 10)].copy()
    risk_rows["priority"] = np.where(
        (risk_rows["delay_days"] > 3) | (risk_rows["inventory_days"] > 60) | (risk_rows["issue_type"] == "异常复发"),
        "高",
        "中",
    )
    show_cols = ["order_id", "region", "supplier", "category", "delay_days", "inventory_days", "issue_type", "priority"]
    st.dataframe(risk_rows[show_cols].head(30), use_container_width=True, hide_index=True)

with tab2:
    st.subheader("02｜Problem Solving：MECE + 5Why")
    problem = st.radio(
        "选择业务问题",
        ["OTD 未达标", "库存周转天数偏高", "异常工单反复出现"],
        horizontal=True,
    )
    if problem == "OTD 未达标":
        why = [
            ("Q", "为什么 OTD 未达到目标？"),
            ("W1", "部分订单实际到货晚于计划到货。"),
            ("W2", "延迟集中在少数供应商和临时需求插单。"),
            ("W3", "临时需求改变了原有采购和入库排程。"),
            ("W4", "计划变更没有触发供应商表现和库存余量联动预警。"),
            ("A", "建立计划变更 + 供应商履约 + 库存余量的联动预警规则。"),
        ]
    elif problem == "库存周转天数偏高":
        why = [
            ("Q", "为什么库存周转偏高？"),
            ("W1", "慢动 SKU 占用库存金额。"),
            ("W2", "需求预测与实际动销存在偏差。"),
            ("W3", "安全库存阈值按经验设置，缺少动态调整。"),
            ("W4", "缺少按区域、品类、动销分层的补货策略。"),
            ("A", "按动销分层调整补货规则，对慢动 SKU 设置清理和降库存策略。"),
        ]
    else:
        why = [
            ("Q", "为什么异常工单反复出现？"),
            ("W1", "同类问题关闭后仍重复发生。"),
            ("W2", "工单只记录处理结果，没有沉淀根因。"),
            ("W3", "责任归属字段不清晰，难以追踪闭环。"),
            ("W4", "缺少复发次数、关闭时长和责任部门的监控看板。"),
            ("A", "建立异常类型、责任部门、复发次数和关闭时长的闭环管理。"),
        ]

    for level, text in why:
        st.markdown(f"**{level}｜{text}**")

    st.markdown("#### MECE 拆解框架")
    mece = pd.DataFrame(
        {
            "一级问题": ["供应端", "需求端", "库存端", "流程端", "数据端"],
            "二级原因": ["交期偏差、产能不足", "临时插单、预测偏差", "慢动 SKU、安全库存偏高", "审批慢、入库排程冲突", "口径不一、预警缺失"],
            "数据指标": ["OTD、平均延迟天数", "需求变更次数、预测偏差率", "库存周转天数、库龄", "工单关闭时长、节点停留", "字段完整率、刷新时效"],
        }
    )
    st.dataframe(mece, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("03｜Digitalization & Automation 自动化方案")
    st.markdown(
        '<div class="section-note">目标：把“人工下载、清洗、截图、发送”的日报流程，改造成“自动获取、自动清洗、自动预警、自动推送”的数字化闭环。</div>',
        unsafe_allow_html=True,
    )
    flow = pd.DataFrame(
        {
            "环节": ["数据下载", "数据清洗", "异常预警", "看板刷新", "报告推送"],
            "原方式": ["人工导出 ERP / 台账", "复制粘贴、筛选字段", "人工查看超期订单", "手动更新图表", "截图发群/邮件"],
            "自动化方式": ["RPA 定时下载", "Power Query 自动合并", "SQL 规则识别", "Power BI 自动刷新", "Power Automate / 飞书机器人"],
            "收益": ["减少重复操作", "口径统一", "提前暴露风险", "报告可追溯", "提升触达效率"],
        }
    )
    st.dataframe(flow, use_container_width=True, hide_index=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("原日报流程", "2h/天")
    c2.metric("自动化后", "25min/天")
    c3.metric("月度节省", "34h")

    st.markdown("#### 自动化流程价值量化")
    value_df = pd.DataFrame(
        {
            "场景": ["日报处理", "异常识别", "报告分发", "口径校验"],
            "优化前": [120, 45, 20, 35],
            "优化后": [25, 10, 3, 8],
        }
    )
    value_df["节省分钟"] = value_df["优化前"] - value_df["优化后"]
    fig = px.bar(value_df, x="场景", y=["优化前", "优化后"], barmode="group", labels={"value": "分钟", "variable": "流程"})
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("04｜AI 数据助手：从业务问题到结构化结论")
    default_prompt = "本月 OTD 没达到 95%，请找出主要影响区域、供应商和原因，并给出业务跟进建议。"
    user_prompt = st.text_area("输入业务问题", value=default_prompt, height=120)
    if st.button("生成分析结论"):
        st.markdown("#### AI 助手输出")
        st.code(
            """结论先行：
本月 OTD 未达标主要受华东与西部区域影响，核心原因是供应商交期偏差、临时补货插单和入库排程冲突。

数据证据：
1. 华东异常贡献占比较高，供应商A、供应商F为重点风险对象。
2. 慢动 SKU 库存周转天数显著高于目标，影响补货灵活性。
3. 异常工单复发集中在交付延迟和库存积压两类问题。

改善动作：
1. 对 OTD < 95% 的供应商建立周度跟进清单。
2. 对慢动 SKU 分层管理，调整安全库存阈值。
3. 用 Power Automate / 飞书机器人推送高风险订单。
4. 将异常原因、责任部门、关闭时长纳入闭环看板。""",
            language="text",
        )

    st.markdown("#### SQL 口径示例")
    st.code(
        """WITH delivery AS (
  SELECT supplier_name, region, category, order_id,
         plan_arrival_date, actual_arrival_date,
         CASE WHEN actual_arrival_date <= plan_arrival_date THEN 1 ELSE 0 END AS is_on_time,
         DATEDIFF(day, plan_arrival_date, actual_arrival_date) AS delay_days
  FROM fact_purchase_order
  WHERE plan_arrival_date BETWEEN '2026-06-01' AND '2026-06-30'
)
SELECT supplier_name, region,
       COUNT(order_id) AS order_cnt,
       SUM(is_on_time) * 1.0 / COUNT(order_id) AS otd_rate,
       AVG(CASE WHEN delay_days > 0 THEN delay_days END) AS avg_delay_days
FROM delivery
GROUP BY supplier_name, region
HAVING SUM(is_on_time) * 1.0 / COUNT(order_id) < 0.95;""",
        language="sql",
    )

with tab5:
    st.subheader("05｜项目如何匹配 PLC COE - Data & Digital Analyst")
    match = pd.DataFrame(
        {
            "JD 模块": [
                "Data Analysis & Visualization",
                "Digitalization & Automation",
                "Problem Solving & Logical Modeling",
                "Learning & Influence",
            ],
            "作品体现": [
                "供应链 KPI 驾驶舱、交互筛选、异常贡献拆解、风险订单清单",
                "RPA / Power Query / SQL / Power Automate 的日报自动化闭环",
                "MECE + 5Why 拆解 OTD、库存、异常复发问题",
                "AI Copilot Prompt、标准化分析输出、可复用方法沉淀",
            ],
            "面试表达": [
                "我不只是做图表，会先统一指标口径，再输出结论先行的分析报告。",
                "我有日报自动化经验，能把重复流程拆成可自动化节点，并量化节省工时。",
                "面对模糊需求，我会先定义业务问题，再翻译成数据需求和工具方案。",
                "我愿意学习新工具，并把个人实践沉淀为团队可复用的知识资产。",
            ],
        }
    )
    st.dataframe(match, use_container_width=True, hide_index=True)

    st.markdown("#### 简历项目描述")
    st.markdown(
        """
**供应链 COE 数据与数字化分析项目（Streamlit 互动作品 / 脱敏版）**

基于模拟/脱敏后的供应链订单、库存、异常工单及供应商表现数据，搭建交互式 KPI 驾驶舱与自动化预警方案，围绕 OTD 准时交付率、库存周转、异常工单关闭率、自动化节省工时等指标进行分析，支持供应链团队从“经验驱动”转向“数据驱动 + 智能增强”。

- 使用 Power Query / SQL 思路整合 ERP 订单、库存台账、异常工单等多源数据，设计供应链单一数据源与指标口径；
- 搭建 Streamlit 互动看板，支持区域、品类、供应商筛选，定位交付延迟、库存积压及异常复发问题；
- 通过 MECE / 5Why 方法拆解 OTD 未达标根因，将模糊业务问题转化为清晰的数据需求与工具方案；
- 设计 RPA / Power Automate 自动化日报流程，将人工日报处理由约 2 小时缩短至 25 分钟，月度节省约 34 小时；
- 设计 AI 数据助手 Prompt，用于快速输出“结论先行 + 数据证据 + 改善动作”的结构化分析报告。
"""
    )

st.caption("脱敏作品集：数据均为模拟数据，不包含任何公司真实业务明细或敏感信息。")
