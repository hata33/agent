# 业务术语表 — Business Glossary

> 本文件按当前后端代码业务域校正，术语只映射到项目真实表。遇到“需确认”的术语，生成 SQL 前先明确口径。

---

## 需确认的术语

### 公司 / 企业 / 企业树

| 用户说法 | 默认含义 | SQL 落点 |
|:---|:---|:---|
| 公司 / 组织公司 | 组织架构里的业务公司 | `sii_org_company.company_id` |
| 公司展示名 | 报表和看板展示名称 | `COALESCE(NULLIF(sii_org_company.short_name, ''), sii_org_company.org_name)` |
| 企业画像 / 工商主体 | 企业基础信息、股东、董事会、诉讼、资质等画像主体 | `sii_org_enterprise.id` |
| 企业树 / 内部企业树 | 系统内部企业/部门树节点 | `sii_enterprise.id` |
| 所属企业 | 用户或组织绑定企业 | `system_users.enterprise_id` 或 `sii_org_company_enterprise_rel.enterprise_id` |

规则：涉及公司名匹配时，默认先查 `sii_org_company`；代码里的展示名优先取 `short_name`，为空再取 `org_name`。需要工商画像、股东、董事会、诉讼、资质时，再通过 `sii_org_company_enterprise_rel` 关联 `sii_org_enterprise`；只要主企业画像时限定 `is_primary = true`。

组织公司同步企业画像时的字段对应：

| 组织公司字段 | 企业画像字段 | 说明 |
|:---|:---|:---|
| `sii_org_company.org_name` | `sii_org_enterprise.name` | 企业全称 |
| `sii_org_company.short_name` | `sii_org_enterprise.short_name` | 企业简称 |
| `sii_org_company.alias_name` | `sii_org_enterprise.common_name` | 常用名 |
| `sii_org_company.former_name` | `sii_org_enterprise.used_name` | 曾用名 |

### 财务指标 / 企业财务指标

| 用户说法 | 默认含义 | SQL 落点 |
|:---|:---|:---|
| 财务指标 | 指标定义、公式、预警规则 | `sii_finance_metric` 及规则表 |
| 企业财务指标 | 某公司某财年的指标配置 | `sii_company_finance_metric` |
| 填报值 | 企业财务填报明细值 | `sii_company_finance_metric_fill_data` |
| 预算值 | 企业财务预算数据 | `sii_company_finance_metric_budget_data` |
| 月度核心指标 | 月度财务指标数据 | `sii_fin_indicator_monthly` |

规则：问“指标有哪些/怎么算”优先查定义表；问“某公司填了多少/完成多少”优先查企业填报和明细表。

### 投资 / 分红 / 重大项目

| 用户说法 | 默认含义 | SQL 落点 |
|:---|:---|:---|
| 投资台账 | 年度投资明细 | `sii_inv_ledger_yearly` |
| 分红 | 年度分红明细 | `sii_inv_dividend_yearly` |
| 投资核心指标 | 动态 JSON 指标 | `sii_inv_core_indicator` |
| 重大项目 KPI / 重点项目进展 | 重点项目进展和亮灯明细 | `inv_project_kpi` |

规则：不要使用旧投资汇总表、`sii_inv_project_kpi`、`sii_inv_project_kpi_measure` 或项目措施旧表；这些不在当前代码业务表白名单内。投资台账和分红默认还要排除 `is_deleted = 1` 的旧记录。

### 绩效 / 部门考核

| 用户说法 | 默认含义 | SQL 落点 |
|:---|:---|:---|
| 绩效考核 | 企业或经营绩效考核 | `sii_perf_assessment_result`、`sii_perf_assessment_rule`、`sii_perf_indicator_meta` |
| 部门考核 | 部门维度考核 | `sii_dept_assessment_result`、`sii_dept_assessment_rule`、`sii_dept_indicator_meta` |
| 里程碑 | 考核任务拆解节点 | `sii_perf_assessment_milestone` 或 `sii_dept_assessment_milestone` |
| 亮灯调整 | 红黄绿灯人工调整记录 | `sii_alarm_light_adjust_record` |

规则：查最终得分、最终亮灯状态用 result 主表；查节点原因或过程明细再下钻 detail/milestone/remark。

---

## 核心业务域

| 业务域 | 主要表 | 说明 |
|:---|:---|:---|
| 组织治理 | `sii_org_company`, `sii_org_enterprise`, `sii_org_shareholder`, `sii_org_board_structure`, `sii_org_director_executive` | 公司、企业画像、股东、董事会、高管 |
| 对外投资与合同 | `sii_org_investment`, `sii_org_equity_change`, `sii_org_business_contract` | 对外投资、股权变动、合同年报明细 |
| 会议与文档 | `sii_org_meeting`, `sii_org_meeting_proposal`, `sii_org_doc_registry`, `sii_org_doc_version` | 会议、议案、文档注册与版本 |
| 财务指标 | `sii_finance_metric`, `sii_fin_indicator_monthly`, `sii_fin_audit_report` | 指标定义、月度数据、审计报告 |
| 企业财务填报 | `sii_company_finance_metric`, `sii_company_finance_metric_fill`, `sii_company_finance_metric_fill_data` | 公司级指标配置、填报批次、填报值 |
| 投资管理 | `sii_inv_ledger_yearly`, `sii_inv_dividend_yearly`, `sii_inv_core_indicator`, `inv_project_kpi` | 年度投资、分红、核心指标、项目 KPI |
| 绩效考核 | `sii_perf_assessment_result`, `sii_dept_assessment_result`, `sii_perf_indicator_meta`, `sii_dept_indicator_meta` | 企业绩效与部门考核 |
| 系统管理 | `system_users`, `system_role`, `system_role_menu`, `system_menu`, `system_dept`, `system_post`, `system_user_post`, `system_tenant`, `system_tenant_package`, `system_dict_data`, `system_dict_type` | 用户、角色菜单、部门岗位、租户套餐、字典 |

---

## 常见过滤口径

| 字段 | 含义 | 常见表 |
|:---|:---|:---|
| `deleted = 0` | MyBatis-Plus 逻辑未删除 | `sii_finance_metric`, `sii_company_finance_metric`, `system_users`, `system_role` |
| `is_deleted = 0` | 业务表自定义未删除 | `sii_org_company`, `sii_org_enterprise`, `sii_org_investment`, `sii_fin_indicator_monthly`, `sii_inv_ledger_yearly`, `sii_inv_dividend_yearly`, `sii_inv_dict`, `inv_project_kpi` |
| `is_enabled = 1` | 投资字典启用状态 | `sii_inv_dict` |
| `status = 0` | 启用/正常 | `system_dict_data`, `system_dict_type`, `system_menu`, `system_role`, `system_dept`, `system_post`, `system_tenant_package` |
| `company_id` | 组织公司 ID | `sii_org_company`, `sii_inv_ledger_yearly`, `sii_inv_dividend_yearly`, `inv_project_kpi` |
| `enterprise_id` | 企业画像 ID | `sii_org_shareholder`, `sii_org_investment`, `sii_org_board_structure`, `sii_org_litigation` |
| `metric_code` | 财务指标编码 | `sii_finance_metric`, `sii_company_finance_metric`, `sii_finance_metric_combination_rel` |

---

## 时间术语

| 用户说法 | 默认解释 |
|:---|:---|
| 年度 | 自然年或财年；涉及企业财务指标时优先看表中的 fiscal/year 字段 |
| 月度 | 自然月；月度财务核心指标优先查 `sii_fin_indicator_monthly` |
| 本期/上期 | 需确认是填报批次、月份、季度还是年度 |
| 同比 | 与去年同期相比 |
| 环比 | 与上一自然期相比 |
| 最近 N 个月 | 从当前月份向前 N 个完整自然月，除非用户明确要求 rolling 窗口 |

---

## 单位与状态

| 类型 | 处理规则 |
|:---|:---|
| 金额 | 先确认字段单位；无法确认时原样输出并标注字段单位未确认 |
| 百分比/完成率 | 不直接 SUM，按业务公式计算或取对应期间状态值 |
| 红黄绿灯 | 作为状态字段处理，不参与数值聚合 |
| JSON 动态指标 | `sii_inv_core_indicator` 等动态 JSON 字段需先确认 JSON key，再提取 |
