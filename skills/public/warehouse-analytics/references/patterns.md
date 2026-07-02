# 常用分析模式 — SQL Templates

> 本文件只保留 Sii-EOSTS 项目代码中真实业务表的查询模式。使用前仍需结合 `review_tables.yaml` 的必加过滤和 `relationships.yaml` 的 JOIN 条件。

---

## 1. 公司名称落点

```sql
SELECT c.company_id,
       COALESCE(NULLIF(c.short_name, ''), c.org_name) AS company_name,
       c.org_name,
       c.short_name
FROM sii_org_company c
WHERE c.is_deleted = 0
  AND c.is_active = 1
  AND (c.org_name ILIKE CONCAT('%', :company_name, '%')
       OR c.short_name ILIKE CONCAT('%', :company_name, '%'));
```

## 2. 组织公司关联企业画像

```sql
SELECT c.company_id,
       COALESCE(NULLIF(c.short_name, ''), c.org_name) AS company_name,
       e.id AS enterprise_id,
       e.name AS enterprise_name
FROM sii_org_company c
LEFT JOIN sii_org_company_enterprise_rel rel ON c.company_id = rel.org_company_id AND rel.is_primary = true
LEFT JOIN sii_org_enterprise e ON rel.enterprise_id = e.id AND e.is_deleted = 0
WHERE c.is_deleted = 0;
```

## 3. 企业财务指标填报值

```sql
SELECT f.company_id,
       COALESCE(NULLIF(c.short_name, ''), f.company_name) AS company_name,
       f.year, f.period_type, f.period_value,
       f.final_display_value, f.final_light_status,
       d.key AS metric_key, d.name AS metric_name, d.value AS metric_value
FROM sii_company_finance_metric_fill f
LEFT JOIN sii_org_company c ON f.company_id = c.company_id AND c.is_deleted = 0
JOIN sii_company_finance_metric_fill_data d ON f.id = d.fill_id AND d.deleted = 0
WHERE f.deleted = 0
  AND f.company_id = :company_id
  AND f.year = :year;
```

## 4. 基础财务指标定义关联企业指标配置

```sql
SELECT m.metric_code, m.metric_name, cm.org_company_id, cm.fiscal_year
FROM sii_finance_metric m
JOIN sii_company_finance_metric cm ON m.metric_code = cm.metric_code AND cm.deleted = 0
WHERE m.deleted = 0
  AND cm.org_company_id = :company_id
  AND cm.fiscal_year = :fiscal_year;
```

## 5. 投资年度明细与分红

```sql
SELECT l.company_id, l.year, l.investment_amount, d.dividend_amount
FROM sii_inv_ledger_yearly l
LEFT JOIN sii_inv_dividend_yearly d
  ON l.company_id = d.company_id AND l.year = d.year AND d.is_deleted = 0
WHERE l.company_id = :company_id
  AND l.is_deleted = 0;
```

## 6. 重点项目进展 / 重大项目 KPI 亮灯

```sql
SELECT k.company_id,
       COALESCE(NULLIF(c.short_name, ''), c.org_name) AS company_name,
       k.project_name, k.milestone_status, k.traffic_light
FROM inv_project_kpi k
LEFT JOIN sii_org_company c ON k.company_id = c.company_id AND c.is_deleted = 0
WHERE k.is_deleted = 0
  AND k.company_id = :company_id;
```

## 7. 绩效考核结果下钻里程碑

```sql
SELECT r.id AS result_id, r.target_company_id, r.total_score, r.traffic_light_status,
       d.id AS detail_id, d.contribute_score
FROM sii_perf_assessment_result r
LEFT JOIN sii_perf_assessment_result_detail d ON r.id = d.result_id AND d.is_deleted = 0
WHERE r.is_deleted = 0
  AND r.target_company_id = :company_id;
```

## 8. 字典值翻译

```sql
SELECT data.label, data.value
FROM system_dict_data data
JOIN system_dict_type type ON data.dict_type = type.type AND type.deleted = 0
WHERE data.deleted = 0
  AND data.status = 0
  AND type.status = 0
  AND data.dict_type = :dict_type;
```

## 9. 用户角色、岗位、菜单权限

```sql
SELECT u.id AS user_id, u.username, u.nickname,
       r.name AS role_name,
       p.name AS post_name,
       m.permission
FROM system_users u
LEFT JOIN system_user_role ur ON u.id = ur.user_id AND ur.deleted = 0
LEFT JOIN system_role r ON ur.role_id = r.id AND r.deleted = 0 AND r.status = 0
LEFT JOIN system_user_post up ON u.id = up.user_id AND up.deleted = 0
LEFT JOIN system_post p ON up.post_id = p.id AND p.deleted = 0 AND p.status = 0
LEFT JOIN system_role_menu rm ON r.id = rm.role_id AND rm.deleted = 0
LEFT JOIN system_menu m ON rm.menu_id = m.id AND m.deleted = 0 AND m.status = 0
WHERE u.deleted = 0
  AND u.id = :user_id;
```
