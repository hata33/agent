# 常见陷阱 — Gotchas Reference

> 本文件按 Sii-EOSTS 后端代码业务口径校正。查询前先检查这里，避免把旧模板表、备份表或数据库里未被代码使用的表带入 SQL。

---

## 表选择陷阱

### 1. 不要使用代码未引用的旧表或实验表

数据库中存在但代码无直接业务引用的 AI、聊天、舆情、搜索、旧财务口径、旧投资汇总、旧重大项目措施，以及 copy/bak/日期后缀表，都不纳入查询口径。

正确做法：
- 投资年度明细使用 `sii_inv_ledger_yearly`，分红使用 `sii_inv_dividend_yearly`；这两张表在代码里都按 `is_deleted = 0` 查询。
- 重点项目进展 / 重大项目 KPI 使用代码实体 `inv_project_kpi`，不要误用数据库里未被当前代码引用的 `sii_inv_project_kpi`、`sii_inv_project_kpi_measure` 等旧口径表。
- 企业财务填报使用 `sii_company_finance_metric`、`sii_company_finance_metric_fill`、`sii_company_finance_metric_fill_data` 等代码表；月度财务指标 `sii_fin_indicator_monthly` 也按 `is_deleted = 0` 取有效数据。
- 投资业务字典 `sii_inv_dict` 默认按 `is_deleted = 0` 和 `is_enabled = 1` 取有效项。
- 基础财务指标定义使用 `sii_finance_metric`。

### 2. 公司名称查询先落到组织公司

涉及公司名称、公司简称、组织范围的问题，先查 `sii_org_company` 获取 `company_id`，再关联企业画像、投资、财务填报或绩效表。页面展示口径优先用 `short_name`，为空时回退 `org_name`；只查在管公司时还要加 `is_active = 1`。

```sql
SELECT c.company_id,
       COALESCE(NULLIF(c.short_name, ''), c.org_name) AS company_name,
       e.name AS enterprise_name
FROM sii_org_company c
LEFT JOIN sii_org_company_enterprise_rel rel ON c.company_id = rel.org_company_id
LEFT JOIN sii_org_enterprise e ON rel.enterprise_id = e.id
WHERE c.is_deleted = 0
  AND c.is_active = 1;
```

### 3. 不要混用 `id`、`company_id`、`enterprise_id`

- `sii_org_company.company_id` 是组织公司主键，财务填报、投资年度明细、分红、重大项目 KPI 常用它关联。
- `sii_org_enterprise.id` 是企业画像主键，股东、董事会、对外投资、诉讼、资质等治理画像表常用它关联。
- `system_users.enterprise_id` 是用户所属企业，不等同于组织公司 `company_id`。

---

## 必加过滤陷阱

### 1. 软删除字段不统一

项目里同时存在 `deleted = 0` 和 `is_deleted = 0` 两类字段。查询前必须看 `review_tables.yaml` 或 `schema.md` 的“必加过滤”。典型示例：

```sql
SELECT * FROM sii_org_company WHERE is_deleted = 0;
SELECT * FROM sii_finance_metric WHERE deleted = 0;
SELECT * FROM system_users WHERE deleted = 0;
```

### 2. 字典、菜单、角色、部门、岗位、租户套餐还要看状态

`system_dict_data`、`system_dict_type`、`system_menu`、`system_role`、`system_dept`、`system_post`、`system_tenant_package` 除了 `deleted = 0`，通常还要限定 `status = 0` 表示启用。否则可能把停用字典、权限节点、岗位或套餐带入结果。

### 3. 财务填报不要把主表当成唯一明细

`sii_company_finance_metric_fill` 不是纯批次头，它还保存最终计算值、最终展示值、亮灯状态等主结果字段。逐项填报值在 `sii_company_finance_metric_fill_data`；预算值在 `sii_company_finance_metric_budget_data`；变更追踪在 `sii_company_finance_metric_fill_data_log`。问最终展示/亮灯优先看主表，问具体字段填了什么再下钻明细。

---

## JOIN 粒度陷阱

### 1. 指标定义和企业指标实例是一对多

`sii_finance_metric.metric_code` 可关联多家企业、多年度的 `sii_company_finance_metric`。如果直接聚合基础指标定义表和企业实例表，行数会膨胀。先限定公司、财年、指标编码，再 JOIN。

### 2. 企业画像子表通常是一对多

`sii_org_enterprise` 到 `sii_org_shareholder`、`sii_org_board_structure`、`sii_org_investment`、`sii_org_business_contract` 都是一对多。统计企业数量时先对企业主表去重，统计明细数量时再用子表。

### 3. 绩效结果主表和明细表不要直接求总分

`sii_perf_assessment_result`、`sii_dept_assessment_result` 是结果主表；对应 detail 表是里程碑或指标明细。查最终分、亮灯状态优先用主表；追责某个节点才下钻 detail/milestone。

---

## 时间与单位陷阱

### 1. 年度表和月度表不能混成一个周期

- `sii_inv_ledger_yearly`、`sii_inv_dividend_yearly` 是年度口径。
- `sii_fin_indicator_monthly` 是月度口径。
- `sii_company_finance_metric_fill_data` 的周期要结合填报批次和指标配置判断。

### 2. 金额字段先确认单位

财务、投资、合同表里的金额字段未必统一为元。输出前先看字段注释、导入来源或业务页面口径；无法确认时不要擅自换算成万元或亿元。

### 3. 比率和亮灯状态不可加总

完成率、资产负债率、ROE、红黄绿灯状态等是比率或状态字段，不能直接 SUM。按公司/期间取最新、取期末或按业务规则重算。

---

## 查询前 Checklist

```
□ 表是否在 review_tables.yaml / schema.md 的 83 张代码白名单内？
□ 是否误用了 copy、bak、旧汇总、AI、聊天、舆情、搜索表？
□ 是否加了 deleted = 0 或 is_deleted = 0？
□ 系统字典/角色/菜单/部门/岗位/租户套餐是否同时限定 status = 0？
□ 公司问题是否先从 sii_org_company.company_id 落点，展示名是否 short_name 优先？
□ 企业画像问题是否通过 sii_org_company_enterprise_rel 转到 sii_org_enterprise.id，是否需要限定 is_primary？
□ JOIN 两边粒度是否一致，是否需要先聚合或去重？
□ 年度、月度、填报批次口径是否与用户问题一致？
□ 金额单位、比率口径、亮灯状态是否确认？
```
