# PLC COE Data & Digital Analyst Streamlit 互动作品

这是针对 `PLC COE - Data & Digital Analyst` 岗位定制的 Streamlit 互动作品集。

## 作品模块

- KPI 驾驶舱：OTD 准时交付率、库存周转天数、异常工单关闭率、自动化节省工时
- 交互筛选：区域、品类、供应商、OTD 目标、库存目标
- 异常拆解：MECE + 5Why 问题定位
- 自动化方案：RPA / Power Query / SQL / Power Automate 流程设计
- AI 助手：将模糊业务问题转为结构化分析结论
- 项目说明：对齐岗位 JD 的四类能力

## 部署到 Streamlit Cloud

1. 新建一个 GitHub 仓库，例如 `plc-coe-data-digital-analyst`
2. 上传本文件夹内的 `app.py` 和 `requirements.txt`
3. 打开 Streamlit Cloud: https://share.streamlit.io/
4. 选择 GitHub 仓库
5. Main file path 填写：`app.py`
6. Deploy

## Boss 作品名称

PLC COE 供应链数据与数字化分析互动看板（脱敏版）

## Boss 作品描述

基于模拟/脱敏后的供应链订单、库存、异常工单及供应商表现数据，使用 Streamlit 搭建交互式 KPI 驾驶舱与自动化预警方案。作品围绕 OTD 准时交付率、库存周转、异常工单关闭率、自动化节省工时等指标进行分析，支持区域、品类、供应商筛选，并展示 MECE/5Why 问题拆解、RPA/Power Automate 自动化流程设计及 AI 数据助手 Prompt 应用能力。

## 简历项目描述

**供应链 COE 数据与数字化分析项目（Streamlit 互动作品 / 脱敏版）**

基于模拟/脱敏后的供应链订单、库存、异常工单及供应商表现数据，搭建交互式 KPI 驾驶舱与自动化预警方案，围绕 OTD 准时交付率、库存周转、异常工单关闭率、自动化节省工时等指标进行分析，支持供应链团队从“经验驱动”转向“数据驱动 + 智能增强”。

- 使用 Power Query / SQL 思路整合 ERP 订单、库存台账、异常工单等多源数据，设计供应链单一数据源与指标口径；
- 搭建 Streamlit 互动看板，支持区域、品类、供应商筛选，定位交付延迟、库存积压及异常复发问题；
- 通过 MECE / 5Why 方法拆解 OTD 未达标根因，将模糊业务问题转化为清晰的数据需求与工具方案；
- 设计 RPA / Power Automate 自动化日报流程，将人工日报处理由约 2 小时缩短至 25 分钟，月度节省约 34 小时；
- 设计 AI 数据助手 Prompt，用于快速输出“结论先行 + 数据证据 + 改善动作”的结构化分析报告。
