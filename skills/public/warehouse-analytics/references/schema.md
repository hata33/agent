# 数据表参考 — Schema Reference

> 本文档已按项目代码业务口径校正。表清单来自 `review_tables.yaml` 中已核对的代码白名单；列结构来自 UAT 只读元数据快照及对应 DO 类。
> 数据库里存在但项目代码没有直接业务引用的试验表、日志表、备份表和旧汇总表已从本文档删除。
> 数据来源: 项目代码 + UAT PostgreSQL public schema（只读校验）
> 校正时间: 2026-06-15 | 表数量: 83 | 口径: 代码优先

---

## 快速索引

| 表名 | 估计行数 | 必加过滤 | 粒度 | 说明 |
|:---|:---|:---|:---|:---|
| `sii_enterprise` | 56 | `deleted = 0` | 每行 = 一个企业树节点 | 企业树（内部企业/部门树节点） |
| `sii_enterprise_default_role` | 47 | 无固定强制过滤 | 每行 = 一个角色配置 | 企业缺省角色配置表 |
| `sii_org_company` | 103 | `is_deleted = 0` | 每行 = 一个公司 | 组织架构公司表 (AI查询时，涉及公司名匹配时先查此表获取 company_id) |
| `sii_org_enterprise` | 104 | `is_deleted = 0` | 每行 = 一个企业画像主体 | 企业基础信息全集表（工商画像主体） |
| `sii_org_company_enterprise_rel` | 12 | 无固定强制过滤 | 每行 = 一条关联关系 | 系统组织公司与企业的关联表 |
| `sii_org_company_perf_scope` | 58 | `is_deleted = 0` | 每行 = 一条配置记录 | 组织公司绩效范围配置 |
| `sii_org_shareholder` | 62 | `is_deleted = 0` | 每行 = 一个股东持股记录 | 企业股东信息表 |
| `sii_org_board_structure` | 3,515 | `is_deleted = 0` | 每行 = 一条董事会成员记录 | 股东会/董事会成员结构分布表 |
| `sii_org_director_executive` | 57 | `is_deleted = 0` | 每行 = 一条高管信息 | 董事会/高管层信息表 |
| `sii_org_investment` | 214 | `is_deleted = 0` | 每行 = 一笔对外投资 | 企业对外投资信息表 |
| `sii_org_equity_change` | 11 | `is_deleted = 0` | 每行 = 一次股权变动 | 企业股权变动明细表 |
| `sii_org_business_contract` | 2,409 | `is_deleted = 0` | 每行 = 一条合同记录 | 签约业务合同年报明细表 |
| `sii_org_basic_system` | 11 | `is_deleted = 0` | 每行 = 一项制度 | 基本制度信息表(董事会/股东会通过) |
| `sii_org_meeting` | -1 | `is_deleted = 0` | 每行 = 一次会议 | 董事会会议记录 |
| `sii_org_meeting_proposal` | 26 | `is_deleted = 0` | 每行 = 一个议案 | 董事会议案明细表 |
| `sii_org_qualification` | 17 | `is_deleted = 0` | 每行 = 一项资质 | 企业资质信息表 |
| `sii_org_qualification_file` | 0 | 无固定强制过滤 | 每行 = 一个附件 | 企业资质附件表 |
| `sii_org_litigation` | 0 | `is_deleted = 0` | 每行 = 一条诉讼记录 | 企业诉讼信息表 |
| `sii_org_strategy_agreement` | -1 | `is_deleted = 0` | 每行 = 一份协议 | 战略合作协议签署记录表 |
| `sii_org_doc_registry` | 0 | `is_deleted = 0` | 每行 = 一份文档注册 | 企业文档注册表(章程/协议/规划/计划) |
| `sii_org_doc_version` | 0 | 无固定强制过滤 | 每行 = 一个文档版本 | 企业文档版本管理表 |
| `sii_finance_metric` | 147 | `deleted = 0` | 每行 = 一个财务指标 | 财务指标表（基础指标全量表） |
| `sii_finance_metric_alert` | 38 | `deleted = 0` | 每行 = 一条报警规则 | 财务指标报警规则表 |
| `sii_finance_metric_calculate` | 52 | 无固定强制过滤 | 每行 = 一个计算公式 | 财务指标计算公式表 |
| `sii_finance_metric_check` | -1 | 无固定强制过滤 | 每行 = 一条验证规则 | 财务指标验证提示表 |
| `sii_finance_metric_combination_rel` | 120 | `deleted = 0` | 每行 = 一条指标关系 | 财务指标-组合指标关系表 |
| `sii_finance_risk_type` | -1 | 无固定强制过滤 | 每行 = 一种风险类型 | 财务风险类型树 |
| `sii_company_finance_metric` | 159 | `deleted = 0` | 每行 = 一家公司一个财年一个指标配置 | 企业财务指标库/公司指标配置表 |
| `sii_company_finance_metric_combination_rel` | -1 | `deleted = 0` | 每行 = 一个企业财务主指标与一个附属基础指标的关系 | 企业财务指标组合附属指标关系表 |
| `sii_company_finance_metric_fill` | 4,844 | `deleted = 0` | 每行 = 一次填报主记录 | 企业财务指标填报主表（批次 + 最终计算/展示/亮灯结果） |
| `sii_company_finance_metric_fill_data` | 12,874 | `deleted = 0` | 每行 = 一条填报数据 | 企业财务指标填报数据明细表 |
| `sii_company_finance_metric_fill_remark` | -1 | `deleted = 0` | 每行 = 一个填报记录的备注 | 企业财务指标填报备注表 |
| `sii_company_finance_metric_budget_data` | 1,148 | `deleted = 0` | 每行 = 一条预算数据 | 企业财务指标预算数据表 |
| `sii_company_finance_metric_alert` | -1 | 无固定强制过滤 | 每行 = 一条报警记录 | 企业财务指标报警记录表 |
| `sii_company_finance_metric_assessment` | -1 | 无固定强制过滤 | 每行 = 一条评估记录 | 企业财务指标评估表 |
| `sii_company_finance_metric_assessment_result` | -1 | 无固定强制过滤 | 每行 = 一条评估结果 | 企业财务指标评估结果表 |
| `sii_company_finance_metric_calculate` | -1 | 无固定强制过滤 | 每行 = 一个计算配置 | 企业财务指标计算配置表 |
| `sii_company_finance_metric_check` | -1 | 无固定强制过滤 | 每行 = 一条检查规则 | 企业财务指标检查表 |
| `sii_company_finance_metric_light` | -1 | 无固定强制过滤 | 每行 = 一条信号灯记录 | 企业财务指标信号灯表 |
| `sii_company_finance_metric_risk` | -1 | 无固定强制过滤 | 每行 = 一条风险记录 | 企业财务指标风险表 |
| `sii_company_finance_metric_history_data` | 158 | 无固定强制过滤 | 每行 = 一条历史数据 | 企业财务指标历史数据表 |
| `sii_company_finance_metric_fill_data_log` | 3,673 | 无固定强制过滤 | 每行 = 一条变更日志 | 企业财务指标填报数据变更日志 |
| `sii_company_finance_metric_fill_import_temp` | -1 | 无固定强制过滤 | 每行 = 一条导入临时数据 | 企业财务指标填报导入临时表 |
| `sii_fin_indicator_monthly` | 1,368 | `is_deleted = 0` | 每行 = 一个指标一个月的数据 | 财务指标月度数据表 |
| `sii_fin_audit_report` | -1 | 无固定强制过滤 | 每行 = 一份审计报告 | 财务审计报告表 |
| `sii_inv_core_indicator` | 45 | 无固定强制过滤 | 每行 = 一家企业一年的核心指标 | 投资企业核心指标信息表（动态列JSON存储） |
| `sii_inv_dict` | 145 | `is_deleted = 0` | 每行 = 一条字典项 | 投资业务数据字典表（启用项再加 is_enabled = 1） |
| `sii_inv_dividend_yearly` | 170 | `is_deleted = 0` | 每行 = 一家公司一年的分红记录 | 历年分红明细表 |
| `sii_inv_ledger_yearly` | 208 | `is_deleted = 0` | 每行 = 一家公司一年的投资记录 | 历年追加投资明细表 |
| `inv_project_kpi` | 34 | 无固定强制过滤 | 每行 = 一个项目里程碑的进展记录 | 重点项目进展 / 重大项目 KPI 明细表 |
| `sii_langchao_report` | -1 | 无固定强制过滤 | 每行 = 一张报表定义 | 浪潮财务报表定义表 |
| `sii_langchao_report_amount_col` | -1 | 无固定强制过滤 | 每行 = 一列金额配置 | 浪潮报表金额列配置表 |
| `sii_langchao_report_item` | 259 | 无固定强制过滤 | 每行 = 一个报表行项目 | 浪潮报表项目表 |
| `sii_langchao_report_item_rel` | -1 | 无固定强制过滤 | 每行 = 一条报表-指标关联 | 浪潮报表项目与指标关系表 |
| `sii_dept_assessment_dimension` | 227 | `is_deleted = 0` | (考核评估相关) | 部门考核维度定义表 |
| `sii_dept_assessment_milestone` | -1 | `is_deleted = 0` | (考核评估相关) | 考核任务里程碑表 (对规则目标的具体拆解节点) |
| `sii_dept_assessment_milestone_remark` | -1 | `deleted = 0` | (考核评估相关) | 里程碑拆分备注表 |
| `sii_dept_assessment_result` | -1 | `is_deleted = 0` | (考核评估相关) | 考核结果主表 (规则层级，存储最终评分和亮灯状态) |
| `sii_dept_assessment_result_detail` | -1 | `is_deleted = 0` | (考核评估相关) | 考核结果明细表 (里程碑层级，用于查看具体哪个节点拖了后腿) |
| `sii_dept_assessment_rule` | 183 | `is_deleted = 0` | (考核评估相关) | 考核规则配置表 (定义年度目标值及算分逻辑) |
| `sii_perf_assessment_completion_record` | -1 | `deleted = 0` | (考核评估相关) | sii_perf_assessment_completion_record |
| `sii_perf_assessment_milestone` | 38 | `is_deleted = 0` | (考核评估相关) | 考核任务里程碑表 (对规则目标的具体拆解节点) |
| `sii_perf_assessment_milestone_remark` | 2 | `deleted = 0` | (考核评估相关) | 里程碑拆分备注表 |
| `sii_perf_assessment_result` | 108 | `is_deleted = 0` | (考核评估相关) | 考核结果主表 (规则层级，存储最终评分和亮灯状态) |
| `sii_perf_assessment_result_detail` | -1 | `is_deleted = 0` | (考核评估相关) | 考核结果明细表 (里程碑层级，用于查看具体哪个节点拖了后腿) |
| `sii_perf_assessment_rule` | 279 | `is_deleted = 0` | (考核评估相关) | 考核规则配置表 (定义年度目标值及算分逻辑) |
| `sii_perf_indicator_meta` | 86 | `is_deleted = 0` | (考核评估相关) | 考核指标元数据表 (绩效指标定义) |
| `sii_dept_indicator_meta` | 76 | 无固定强制过滤 | 每行 = 一个部门指标定义 | 部门指标元数据表 |
| `sii_sys_file_upload_log` | 271 | 无固定强制过滤 | 每行 = 一次文件上传 | 统一文件上传日志表 |
| `sii_alarm_light_adjust_record` | -1 | 无固定强制过滤 | 每行 = 一次调整记录 | 预警灯调整记录表 |
| `sii_user_org_company_scope` | 1 | 无固定强制过滤 | 每行 = 一条用户-公司范围 | 用户可访问企业公司范围表 |
| `system_users` | 58 | `deleted = 0` | 每行 = 一个用户 | 系统用户表 |
| `system_dept` | 9 | `deleted = 0` | 每行 = 一个部门 | 部门表 |
| `system_post` | 4 | `deleted = 0` | 每行 = 一个岗位 | 岗位信息表 |
| `system_user_post` | 2 | `deleted = 0` | 每行 = 一条用户-岗位关系 | 用户岗位关联表 |
| `system_dict_data` | 715 | `deleted = 0` | 每行 = 一条字典数据 | 字典数据表 |
| `system_dict_type` | 123 | `deleted = 0` | 每行 = 一种字典类型 | 字典类型表 |
| `system_role` | 24 | `deleted = 0` | 每行 = 一个角色 | 角色信息表 |
| `system_menu` | 388 | `deleted = 0` | 每行 = 一个菜单或权限节点 | 菜单权限表 |
| `system_role_menu` | 1,629 | `deleted = 0` | 每行 = 一条角色-菜单关系 | 角色菜单关联表 |
| `system_tenant` | 3 | `deleted = 0` | 每行 = 一个租户 | 租户表 |
| `system_tenant_package` | -1 | `deleted = 0` | 每行 = 一个租户套餐 | 租户套餐表 |
| `system_user_role` | 47 | `deleted = 0` | 每行 = 一条用户-角色关系 | 用户角色关联表 |

---

## sii_enterprise
**说明**: 企业树（内部企业/部门树节点）
**估计行数**: 56
**粒度**: 每行 = 一个企业树节点
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_enterprise_seq'::regclass) | 编号 |
| `name` | character varying | ✗ |  | 企业名称 |
| `short_name` | character varying | ✓ |  | 企业名称 |
| `establish_date` | date | ✓ |  | 成立时间 |
| `legal_person` | character varying | ✓ |  | 法人 |
| `registered_capital` | numeric | ✓ |  | 注册资本（万元） |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `parent_id` | bigint | ✓ | 0 | 父企业ID |
| `node_type` | smallint | ✗ | 0 | 节点类型（0企业 1部门） |
| `sort` | integer | ✗ | 0 | 显示顺序 |

---

## sii_enterprise_default_role
**说明**: 企业缺省角色配置表
**估计行数**: 47
**粒度**: 每行 = 一个角色配置
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_enterprise_default_role_seq'::regclass) | （待补充） |
| `enterprise_id` | bigint | ✗ |  | （待补充） |
| `role_id` | bigint | ✗ |  | （待补充） |
| `creator` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `updater` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `deleted` | smallint | ✗ | 0 | （待补充） |

---

## sii_org_company
**说明**: 组织架构公司表 (AI查询时，涉及公司名匹配时先查此表获取 company_id)
**估计行数**: 103
**粒度**: 每行 = 一个公司
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `company_id` | integer | ✗ | nextval('org_company_company_id_seq'::regclass) | 物理主键ID (内部唯一标识) |
| `org_name` | character varying | ✗ |  | 企业全称 (SQL查询核心字段，如: WHERE org_name LIKE...) |
| `short_name` | character varying | ✓ |  | 公司简称 (用于报表表头展示) |
| `alias_name` | character varying | ✓ |  | 公司别名/昵称 (用于模糊搜索) |
| `former_name` | character varying | ✓ |  | 公司曾用名 (用于历史数据回溯) |
| `org_code` | character varying | ✓ |  | 组织业务编码 (规则: 投资年YYYY+部门+序号，如 20250101) |
| `credit_code` | character varying | ✓ |  | 统一社会信用代码 |
| `parent_id` | bigint | ✓ | 0 | 父级公司ID (关联本表 company_id，用于构建树形组织架构) |
| `org_type` | character varying | ✓ |  | 业务板块分类 (如: 金融板块, 实业板块, 职能部门) |
| `invest_start_year` | smallint | ✓ |  | 投资起始年份 (YYYY) |
| `invest_dept_code` | character varying | ✓ |  | 投资部门编码: 00-公司投资, 01-战投部, 02-投资部 |
| `invest_year_index` | character varying | ✓ |  | 年度投资序号 (两位数) |
| `sort_order` | integer | ✓ | 0 | 排序权重 (数值越小越靠前) |
| `is_active` | smallint | ✓ | 1 | 经营状态枚举: 1-在管(有效), 0-非在管(历史/退出) |
| `is_deleted` | smallint | ✓ | 0 | 逻辑删除标记: 1-已删除, 0-正常 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录更新时间 |
| `org_level` | smallint | ✓ |  | （待补充） |
| `property_level` | smallint | ✓ |  | 产权层级 (对应图表中的产权层级，如 1, 2, 3, 4, 5) |
| `management_level` | smallint | ✓ |  | 管理层级 (对应图表中的管理层级，如 1, 2, 3) |
| `management_method` | character varying | ✓ |  | 管理方式 (如: 起始一级, 直接管理, 一体化管理, 空壳化管理) |
| `management_subdivision` | character varying | ✓ |  | 方式细分 (如: 委管一级, 集中管理, 股权平台, 非正常经营) |
| `remarks` | character varying | ✓ |  | 备注信息 (如: 未实际运营，无人员；已公告清算) |
| `holding_ratio` | numeric | ✓ |  | 控股比例/持股比例百分值 (如: 100.00, 51.00) |
| `operating_status` | character varying | ✓ |  | 企业经营状态，关联字典类型 company_operating_status：1-持有1年,2-持有2年,3-持有3年,4-持有超3年,5-拟调整,6-清算中,7-准备清算,8-拟退出,9-已退出 |
| `accounting_method` | character varying | ✓ |  | 核算方法（关联字典：accounting_method_dict） |
| `name_pinyin_code` | character varying | ✓ |  | 企业名称首拼码 (由org_name、short_name、alias_name自动提取大写首字母拼接) |

---

## sii_org_enterprise
**说明**: 企业基础信息全集表（工商画像主体）
**估计行数**: 104
**粒度**: 每行 = 一个企业画像主体
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('org_enterprise_id_seq'::regclass) | 主键ID |
| `name` | character varying | ✗ |  | 企业全称 |
| `short_name` | character varying | ✓ |  | 企业简称 |
| `parent_id` | bigint | ✓ |  | 父企业ID (构建集团树形结构) |
| `legal_person` | character varying | ✓ |  | 法定代表人 |
| `credit_code` | character varying | ✗ |  | 统一社会信用代码 |
| `industry_category` | character varying | ✓ |  | 国标行业:sii_inv_dict.dict_type=industry_category |
| `registration_address` | text | ✓ |  | 注册地址 |
| `business_scope` | text | ✓ |  | 经营范围 |
| `operating_period_end` | date | ✓ |  | 营业期限止 |
| `status` | character varying | ✓ | '存续'::character varying | 经营状态:sii_inv_dict.dict_type=enterprise_status |
| `company_type` | character varying | ✓ |  | 企业类型:sii_inv_dict.dict_type=company_type |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `used_name` | character varying | ✓ |  | 企业曾用名 |
| `common_name` | character varying | ✓ |  | 常用名 |
| `reg_number` | character varying | ✓ |  | 工商注册号 |
| `tax_id` | character varying | ✓ |  | 纳税人识别号 |
| `org_code` | character varying | ✓ |  | 组织机构代码 |
| `tax_qualification` | character varying | ✓ |  | 纳税人资质:sii_inv_dict.dict_type=tax_qualification |
| `employee_count` | character varying | ✓ |  | 人员规模:sii_inv_dict.dict_type=employee_scale |
| `english_name` | character varying | ✓ |  | 英文名称 |
| `comm_address` | character varying | ✓ |  | 通信地址 |
| `reg_authority` | character varying | ✓ |  | 登记机关 |
| `operating_period_start` | date | ✓ |  | 营业期限起 |
| `insurance_count` | character varying | ✓ |  | 参保人数 |
| `detailed_address` | character varying | ✓ |  | 详细地址 |
| `registered_capital_amount` | numeric | ✓ |  | 注册资本(万元) |
| `paid_in_capital_amount` | numeric | ✓ |  | 实缴资本(万元) |
| `approval_date` | date | ✓ |  | 核准日期 |
| `logo_file_url` | character varying | ✓ |  | 企业Logo地址 |
| `name_pinyin_code` | character varying | ✓ |  | 企业名称首拼码 |

---

## sii_org_company_enterprise_rel
**说明**: 系统组织公司与企业的关联表
**估计行数**: 12
**粒度**: 每行 = 一条关联关系
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_org_company_enterprise_rel_seq'::regclass) | 主键ID |
| `org_company_id` | bigint | ✗ |  | 组织公司ID |
| `enterprise_id` | bigint | ✗ |  | 企业ID |
| `rel_type` | character varying | ✗ |  | 关联关系类型 |
| `is_primary` | boolean | ✗ | false | 是否主关联 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_org_company_perf_scope
**说明**: 组织公司绩效范围配置
**估计行数**: 58
**粒度**: 每行 = 一条配置记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `company_id` | integer | ✗ |  | 物理主键ID (内部唯一标识) |
| `category_code` | character varying | ✗ |  | 企业考核类型代码sii_inv_dict.dict_code::dict_type=perf_category_l1 |
| `category_name` | character varying | ✓ |  | 企业考核类型名称sii_inv_dict.dict_name::dict_type=perf_category_l1 |
| `sort_order` | integer | ✓ | 0 | 排序权重 (数值越小越靠前) |
| `is_active` | smallint | ✓ | 1 | 考核状态枚举: 1-考核(有效), 0-不考核 |
| `is_deleted` | smallint | ✓ | 0 | 逻辑删除标记: 1-已删除, 0-正常 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录更新时间 |

---

## sii_org_shareholder
**说明**: 企业股东信息表
**估计行数**: 62
**粒度**: 每行 = 一个股东持股记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | （待补充） |
| `enterprise_id` | integer | ✗ |  | 关联企业ID |
| `shareholder_name` | character varying | ✗ |  | 股东名称 |
| `share_ratio` | numeric | ✗ |  | 持股比例(%) |
| `shares_count` | bigint | ✓ |  | 持股数量(万股) |
| `share_type` | character varying | ✓ |  | 股份类型 |
| `is_state_owned` | smallint | ✓ | 0 | 是否国资股东 |
| `pledge_status` | character varying | ✓ |  | 股权质押状态 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_board_structure
**说明**: 股东会/董事会成员结构分布表
**估计行数**: 3,515
**粒度**: 每行 = 一条董事会成员记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `shareholder_name` | character varying | ✗ |  | 股东名称 |
| `share_ratio` | character varying | ✓ |  | 持股比例(%) |
| `chairman_name` | character varying | ✓ |  | 董事长 |
| `vice_chairman_name` | character varying | ✓ |  | 副董事长 |
| `director_name` | character varying | ✓ |  | 董事 |
| `general_manager` | character varying | ✓ |  | 总经理 |
| `vice_general_manager` | character varying | ✓ |  | 副总经理 |
| `cfo_name` | character varying | ✓ |  | 财务总监 |
| `term_end_date` | date | ✓ |  | 应换届时间 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_director_executive
**说明**: 董事会/高管层信息表
**估计行数**: 57
**粒度**: 每行 = 一条高管信息
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 关联企业ID |
| `person_name` | character varying | ✗ |  | 姓名 |
| `position` | character varying | ✗ |  | 职务:sii_inv_dict.dict_type=executive_position |
| `affiliated_company` | character varying | ✓ |  | 所属企业/委派单位 |
| `term_end_date` | date | ✓ |  | 应换届时间 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `file_url` | character varying | ✓ |  | 委派函/提名图附件地址 |

---

## sii_org_investment
**说明**: 企业对外投资信息表
**估计行数**: 214
**粒度**: 每行 = 一笔对外投资
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 投资企业ID (关联 sii_org_enterprise.id) |
| `invested_company_name` | character varying | ✗ |  | 被投资企业名称 |
| `first_invest_date` | date | ✓ |  | 首次投资时间 |
| `status` | smallint | ✗ | 1 | 经营状态 (1:存续, 2:注销) |
| `establish_date` | date | ✓ |  | 被投资企业成立日期 |
| `share_ratio` | numeric | ✓ |  | 持股比例 (%) |
| `capital_contribution` | numeric | ✓ |  | 认缴出资额 (单位: 万元) |
| `reg_address` | character varying | ✓ |  | 被投资企业注册地址 |
| `comm_address_detail` | character varying | ✓ |  | 通信地址 (需精确到门牌号) |
| `industry_category` | character varying | ✓ |  | 所属行业分类 |
| `is_deleted` | smallint | ✗ | 0 | 逻辑删除标志 (0:正常, 1:已删除) |
| `creator_code` | character varying | ✓ | ''::character varying | 创建人工号 |
| `creator_name` | character varying | ✓ | ''::character varying | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |
| `updater_code` | character varying | ✓ | ''::character varying | 最后更新人工号 |
| `updater_name` | character varying | ✓ | ''::character varying | 最后更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录最后更新时间 |
| `invested_company_id` | integer | ✓ |  | 被投资企业ID |

---

## sii_org_equity_change
**说明**: 企业股权变动明细表
**估计行数**: 11
**粒度**: 每行 = 一次股权变动
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `change_date` | date | ✗ |  | 变动时间 |
| `change_type` | character varying | ✓ |  | 变动类型:sii_inv_dict.dict_type=equity_change_type |
| `valuation_amount` | numeric | ✓ |  | 估值记录(万元) |
| `valuation_file_url` | character varying | ✓ |  | 估值记录表附件 |
| `transaction_amount` | numeric | ✓ |  | 交易金额(万元) |
| `invest_income_amount` | numeric | ✓ |  | 投资收益(万元) |
| `share_ratio` | character varying | ✓ |  | 持股变动情况(如:95.00%) |
| `transaction_file_url` | character varying | ✓ |  | 交易文件附件(多个逗号分隔) |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_business_contract
**说明**: 签约业务合同年报明细表
**估计行数**: 2,409
**粒度**: 每行 = 一条合同记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `record_year` | integer | ✗ |  | 记录年份 |
| `record_period` | character varying | ✗ |  | 期间类型:sii_inv_dict.dict_type=record_period (TARGET, 01~12, YEAR) |
| `sector_1_amount` | numeric | ✓ |  | 板块1金额(万元) |
| `sector_2_amount` | numeric | ✓ |  | 板块2金额(万元) |
| `sector_3_amount` | numeric | ✓ |  | 板块3金额(万元) |
| `sector_4_amount` | numeric | ✓ |  | 板块4金额(万元) |
| `ledger_file_url` | character varying | ✓ |  | 合同台账附件 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_basic_system
**说明**: 基本制度信息表(董事会/股东会通过)
**估计行数**: 11
**粒度**: 每行 = 一项制度
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `system_name` | character varying | ✗ |  | 制度名称(如:公司章程) |
| `board_pass_date` | character varying | ✓ |  | 董事会通过时间(如:2025-02) |
| `file_url` | character varying | ✓ |  | 附件地址 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_meeting
**说明**: 董事会会议记录
**估计行数**: -1
**粒度**: 每行 = 一次会议
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | （待补充） |
| `enterprise_id` | integer | ✗ |  | （待补充） |
| `meeting_name` | character varying | ✗ |  | （待补充） |
| `meeting_type` | character varying | ✗ |  | （待补充） |
| `scheduled_time` | timestamp without time zone | ✗ |  | （待补充） |
| `location` | character varying | ✓ |  | （待补充） |
| `pre_minutes_attach_id` | bigint | ✓ |  | （待补充） |
| `resolution_time` | timestamp without time zone | ✓ |  | （待补充） |
| `resolution_text_attach_id` | bigint | ✓ |  | （待补充） |
| `status` | character varying | ✓ | '已召开'::character varying | （待补充） |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_meeting_proposal
**说明**: 董事会议案明细表
**估计行数**: 26
**粒度**: 每行 = 一个议案
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_org_meeting_proposal_id_seq'::regclass) | （待补充） |
| `meeting_id` | integer | ✗ |  | （待补充） |
| `proposal_name` | character varying | ✗ |  | （待补充） |
| `proposal_type` | character varying | ✓ |  | （待补充） |
| `material_attach_id` | bigint | ✓ |  | （待补充） |
| `is_same_as_prev` | boolean | ✓ | false | （待补充） |
| `vote_result` | character varying | ✓ |  | （待补充） |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_qualification
**说明**: 企业资质信息表
**估计行数**: 17
**粒度**: 每行 = 一项资质
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 关联企业ID (关联 sii_org_enterprise.id) |
| `qual_name` | character varying | ✗ |  | 资质名称 (如：高新技术企业证书) |
| `industry_type` | character varying | ✓ |  | 资质所属的行业分类 |
| `valid_start_date` | date | ✓ |  | 资质有效期开始日期 |
| `valid_end_date` | date | ✓ |  | 资质有效期结束日期 |
| `approval_org` | character varying | ✓ |  | 资质批准/颁发机构 |
| `business_scope` | text | ✓ |  | 资质允许开展的业务范围描述 |
| `is_deleted` | smallint | ✗ | 0 | 逻辑删除标志 (0:正常, 1:已删除) |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |
| `updater_code` | character varying | ✓ |  | 最后更新人工号 |
| `updater_name` | character varying | ✓ |  | 最后更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录最后更新时间 |

---

## sii_org_qualification_file
**说明**: 企业资质附件表
**估计行数**: 0
**粒度**: 每行 = 一个附件
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `qualification_id` | integer | ✗ |  | 关联资质主表ID (关联 sii_org_qualification.id) |
| `file_name` | character varying | ✗ |  | 文件原始名称 |
| `file_url` | character varying | ✗ |  | 文件存储路径或下载URL |
| `file_size` | bigint | ✓ |  | 文件大小 (单位: 字节) |
| `upload_remark` | character varying | ✓ |  | 文件上传备注说明 |
| `is_deleted` | smallint | ✗ | 0 | 逻辑删除标志 (0:正常, 1:已删除) |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |

---

## sii_org_litigation
**说明**: 企业诉讼信息表
**估计行数**: 0
**粒度**: 每行 = 一条诉讼记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | （待补充） |
| `enterprise_id` | integer | ✗ |  | 关联企业 ID |
| `case_name` | character varying | ✗ |  | 案件名称 |
| `case_stage` | character varying | ✗ |  | 所处阶段 (民事一审/二审/执行/仲裁等) |
| `case_number` | character varying | ✗ |  | 案号 |
| `cause_of_action` | character varying | ✗ |  | 案由 |
| `plaintiff` | text | ✗ |  | 原告 (多原告用换行分隔) |
| `defendant` | text | ✗ |  | 被告 (多被告用换行分隔) |
| `court_name` | character varying | ✓ |  | 法院名称 |
| `court_division` | character varying | ✓ |  | 法庭/审判庭 |
| `process_node` | character varying | ✓ |  | 流程节点描述 (如：2025-12-17 14:00 开庭公告) |
| `node_date` | timestamp without time zone | ✓ |  | 节点时间 (用于排序和筛选) |
| `data_maintain_date` | date | ✓ |  | 数据维护时间 (业务最后更新日期) |
| `remark` | text | ✓ |  | 备注 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_org_strategy_agreement
**说明**: 战略合作协议签署记录表
**估计行数**: -1
**粒度**: 每行 = 一份协议
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 关联企业ID (关联 sii_org_enterprise.id) |
| `agreement_name` | character varying | ✗ |  | 协议名称 |
| `partner_name` | character varying | ✗ |  | 签约对象名称 |
| `sign_date` | date | ✓ |  | 签约日期 |
| `start_date` | date | ✓ |  | 协议有效期开始日期 |
| `end_date` | date | ✓ |  | 协议有效期结束日期 |
| `content_summary` | text | ✓ |  | 合作主要内容简述 |
| `file_url` | character varying | ✗ |  | 协议文件存储路径/URL |
| `is_deleted` | smallint | ✓ | 0 | 逻辑删除标志 (0:正常, 1:已删除) |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |
| `updater_code` | character varying | ✓ |  | 最后更新人工号 |
| `updater_name` | character varying | ✓ |  | 最后更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录最后更新时间 |

---

## sii_org_doc_registry
**说明**: 企业文档注册表(章程/协议/规划/计划)
**估计行数**: 0
**粒度**: 每行 = 一份文档注册
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 关联企业ID |
| `doc_type` | character varying | ✗ |  | 文档分类:sii_inv_dict.dict_type=doc_registry_type |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `parent_id` | integer | ✓ | 0 | 父文档ID(用于修正案/补充协议关联主表ID) |
| `doc_name` | character varying | ✗ |  | 文档名称(如:公司章程、章程修正案) |
| `file_url` | character varying | ✓ |  | 附件地址 |

---

## sii_org_doc_version
**说明**: 企业文档版本管理表
**估计行数**: 0
**粒度**: 每行 = 一个文档版本
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `registry_id` | integer | ✗ |  | 关联文档注册表ID (关联 sii_org_doc_registry.id) |
| `version_name` | character varying | ✗ |  | 版本名称或文件名 |
| `file_url` | character varying | ✗ |  | 文件存储路径或下载URL |
| `file_size` | bigint | ✓ |  | 文件大小 (单位: 字节) |
| `version_remark` | character varying | ✓ |  | 版本备注说明 |
| `upload_date` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 文件上传时间 |
| `is_deleted` | smallint | ✓ | 0 | 逻辑删除标志 (0:正常, 1:已删除) |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 记录创建时间 |

---

## sii_finance_metric
**说明**: 财务指标表（基础指标全量表）
**估计行数**: 147
**粒度**: 每行 = 一个财务指标
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_finance_metric_id_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✗ |  | 指标编码(唯一) |
| `metric_name` | character varying | ✗ |  | 指标名称 |
| `metric_type` | smallint | ✗ |  | 指标类型:数值(小数点后两位)、比值((小数点后两位))、百分比(小数点后两位)、文本、组合展示、数值(无小数点)、选项、判断 |
| `metric_source` | smallint | ✗ |  | 指标来源:人工录入、浪潮财务系统、代码生成 |
| `status` | smallint | ✗ |  | 状态:启用、禁用 |
| `metric_attr` | smallint | ✗ |  | 指标属性:预警指标、非预警指标 |
| `data_type` | smallint | ✗ |  | 数据类型:原始数据、计算数据 |
| `data_category` | smallint | ✓ |  | 数据分类:更新值、预填值 |
| `fill_frequency` | smallint | ✓ |  | 填写频率:每月、每年、单词、不限 |
| `metric_desc` | character varying | ✓ |  | 指标描述 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `rel_metric` | character varying | ✓ |  | 关联的信息收集指标 |

---

## sii_finance_metric_alert
**说明**: 财务指标报警规则表
**估计行数**: 38
**粒度**: 每行 = 一条报警规则
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_finance_metric_alert_id_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✗ |  | 指标code |
| `risk_type_id` | bigint | ✗ |  | 风险领域类型id |
| `red_formula` | character varying | ✓ |  | 红灯报警触发公式 |
| `yellow_formula` | character varying | ✓ |  | 黄灯报警触发公式 |
| `rule_desc` | character varying | ✗ |  | 预警规则描述 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_finance_metric_calculate
**说明**: 财务指标计算公式表
**估计行数**: 52
**粒度**: 每行 = 一个计算公式
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_finance_metric_formula_id_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✗ |  | 财务指标code |
| `formula` | character varying | ✓ |  | 计算公式 |
| `formula_preview` | character varying | ✓ |  | 计算公式预览 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_finance_metric_check
**说明**: 财务指标验证提示表
**估计行数**: -1
**粒度**: 每行 = 一条验证规则
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_finance_metric_check_id_seq'::regclass) | 主键 |
| `metric_id` | bigint | ✗ |  | 财务指标id |
| `formula` | character varying | ✓ |  | 验证规则公式 |
| `formula_preview` | character varying | ✓ |  | 验证规则公式预览 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_finance_metric_combination_rel
**说明**: 财务指标-组合指标关系表
**估计行数**: 120
**粒度**: 每行 = 一条指标关系
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_finance_metric_combination_rel_id_seq'::regclass) | 主键 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `primary_id` | bigint | ✓ |  | 主指标id |
| `attach_id` | bigint | ✓ |  | 附属指标id |
| `order` | smallint | ✓ |  | 排序 |
| `primary_code` | character varying | ✓ |  | 主指标 |
| `attach_code` | character varying | ✓ |  | 附属指标 |

---

## sii_finance_risk_type
**说明**: 财务风险类型树
**估计行数**: -1
**粒度**: 每行 = 一种风险类型
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_risk_type_seq'::regclass) | 主键 |
| `parent_id` | bigint | ✓ | 0 | 父级ID，0表示顶级 |
| `code` | character varying | ✗ |  | 类型编码 |
| `name` | character varying | ✗ |  | 类型名称 |
| `description` | character varying | ✓ |  | 描述 |
| `sort_order` | integer | ✓ | 0 | 排序 |
| `status` | smallint | ✗ | 0 | 状态：0=正常, 1=禁用 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户 |

---

## sii_company_finance_metric
**说明**: 企业财务指标库/公司指标配置表
**估计行数**: 159
**粒度**: 每行 = 一家公司一个财年一个指标配置
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_id_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✗ |  | 财务指标编码 |
| `org_company_id` | bigint | ✗ |  | 企业id |
| `metric_category` | smallint | ✗ | 2 | 指标分类:考核指标、其他关注指标 |
| `allow_multiple_entries` | smallint | ✗ | 2 | 是否允许填写多条:允许、不允许 |
| `maintenance_method` | smallint | ✗ | 2 | 维护方式:各公司自行维护、信投本部维护 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `fiscal_year` | smallint | ✗ |  | 指标年份 |
| `rel_metric` | character varying | ✓ |  | 关联的信息收集指标 |

---

## sii_company_finance_metric_combination_rel
**说明**: 企业财务指标组合附属指标关系表
**估计行数**: -1
**粒度**: 每行 = 一个企业财务主指标与一个附属基础指标的关系
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_combination_rel_id_seq'::regclass) | （待补充） |
| `creator` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `updater` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `deleted` | smallint | ✗ | 0 | （待补充） |
| `primary_id` | bigint | ✗ |  | （待补充） |
| `attach_code` | character varying | ✗ |  | （待补充） |
| `order` | smallint | ✓ |  | （待补充） |

---

## sii_company_finance_metric_fill
**说明**: 企业财务指标填报主表（批次 + 最终计算/展示/亮灯结果）
**估计行数**: 4,844
**粒度**: 每行 = 一次填报主记录
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_seq'::regclass) | 主键 |
| `batch_no` | character varying | ✗ |  | 批次 |
| `year` | integer | ✗ |  | 年份 |
| `period_type` | smallint | ✓ |  | 周期类型 |
| `period_value` | character varying | ✓ |  | 周期标识 |
| `company_id` | integer | ✗ |  | 公司id |
| `company_code` | character varying | ✓ |  | 公司code |
| `company_name` | character varying | ✓ |  | 公司名称 |
| `company_alias_name` | character varying | ✓ |  | 公司别名 |
| `metric_code` | character varying | ✗ |  | 指标编码(唯一) |
| `metric_name` | character varying | ✗ |  | 指标名称 |
| `metric_type` | smallint | ✓ |  | 指标类型:数值(小数点后两位)、比值((小数点后两位))、百分比(小数点后两位)、文本、组合展示、数值(无小数点)、选项、判断 |
| `metric_source` | smallint | ✓ |  | 指标来源:人工录入、浪潮财务系统、代码生成 |
| `status` | smallint | ✓ |  | 状态:启用、禁用 |
| `metric_attr` | smallint | ✓ |  | 指标属性:预警指标、非预警指标 |
| `data_type` | smallint | ✓ |  | 数据类型:原始数据、计算数据 |
| `data_category` | smallint | ✓ |  | 数据分类:更新值、预填值 |
| `fill_frequency` | smallint | ✓ |  | 填写频率:每月、每年、单词、不限 |
| `risk_type_id` | bigint | ✓ |  | 风险领域类型id |
| `red_formula` | character varying | ✓ |  | 红灯报警触发公式 |
| `yellow_formula` | character varying | ✓ |  | 黄灯报警触发公式 |
| `rule_desc` | character varying | ✓ |  | 预警规则描述 |
| `formula` | character varying | ✓ |  | 计算公式 |
| `formula_preview` | character varying | ✓ |  | 计算公式预览 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `fill_status` | smallint | ✓ |  | 审批状态 |
| `final_calc_value` | character varying | ✓ |  | 最终计算值 (实际发生的数值) |
| `final_display_value` | character varying | ✓ |  | 最终展示值 (带单位或百分号的文本) |
| `light_status` | smallint | ✗ | 0 | 原始亮灯状态枚举: 1-绿灯(正常), 2-黄灯(预警), 3-红灯(高风险/阻断) |
| `final_light_status` | smallint | ✗ | 0 | 亮灯状态枚举: 1-绿灯(正常), 2-黄灯(预警), 3-红灯(高风险/阻断) |
| `filler` | character varying | ✓ | ''::character varying | 填报者 |
| `fill_time` | timestamp without time zone | ✗ | now() | 填报时间 |
| `auditor` | character varying | ✓ | ''::character varying | 审核者 |
| `audit_time` | timestamp without time zone | ✗ | now() | 审核时间 |
| `return_reason` | character varying | ✓ |  | 退回原因 |
| `remark` | character varying | ✓ |  | 备注 |
| `invertment_org_company_data` | text | ✓ |  | 个别指标拆分逻辑 |
| `split_formula` | text | ✓ |  | 计算过程 |

---

## sii_company_finance_metric_fill_data
**说明**: 企业财务指标填报数据明细表
**估计行数**: 12,874
**粒度**: 每行 = 一条填报数据
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_data_seq'::regclass) | 主键 |
| `fill_id` | bigint | ✗ |  | 填报记录ID |
| `key` | character varying | ✓ |  | 填报项 |
| `name` | character varying | ✓ |  | 填报名 |
| `value` | character varying | ✓ | NULL::character varying | 填报项值 |
| `remark` | character varying | ✓ |  | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_fill_remark
**说明**: 企业财务指标填报备注表
**估计行数**: -1
**粒度**: 每行 = 一个填报记录的备注
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_remark_seq'::regclass) | 主键 |
| `fill_id` | bigint | ✗ |  | 填报记录ID |
| `remark` | character varying | ✓ |  | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_budget_data
**说明**: 企业财务指标预算数据表
**估计行数**: 1,148
**粒度**: 每行 = 一条预算数据
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_data_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✓ |  | 指标编号 |
| `remark` | character varying | ✓ |  | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `company_id` | integer | ✗ |  | 公司id |
| `batch_no` | character varying | ✗ |  | 批次号 |
| `year` | integer | ✗ |  | 年份 |
| `metric_name` | character varying | ✓ |  | 指标名 |
| `metric_value` | character varying | ✓ | NULL::character varying | 指标值 |
| `month` | integer | ✗ |  | 月份 |
| `indicator_code` | character varying | ✓ |  | 预警指标编号 |

---

## sii_company_finance_metric_alert
**说明**: 企业财务指标报警记录表
**估计行数**: -1
**粒度**: 每行 = 一条报警记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_alert_id_seq'::regclass) | 主键 |
| `company_metric_id` | bigint | ✗ |  | 公司指标id |
| `risk_type_id` | bigint | ✗ |  | 风险领域类型id |
| `red_formula` | character varying | ✓ |  | 红灯报警触发公式 |
| `yellow_formula` | character varying | ✓ |  | 黄灯报警触发公式 |
| `rule_desc` | character varying | ✗ |  | 预警规则描述 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_assessment
**说明**: 企业财务指标评估表
**估计行数**: -1
**粒度**: 每行 = 一条评估记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_assessment_id_seq'::regclass) | 主键 |
| `company_metric_id` | bigint | ✗ |  | 企业指标id |
| `base_score` | smallint | ✗ |  | 考核基本分值 |
| `max_bonus_score` | smallint | ✓ |  | 考核加分最高分值 |
| `budget_value` | bigint | ✗ |  | 预算制 |
| `assessment_content` | character varying | ✗ |  | 考核内容 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_assessment_result
**说明**: 企业财务指标评估结果表
**估计行数**: -1
**粒度**: 每行 = 一条评估结果
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_assessment_result_id_seq'::regclass) | （待补充） |
| `final_score` | smallint | ✓ |  | 最终得分 |
| `completion_result` | character varying | ✓ |  | 完成情况描述 |
| `basic_score` | smallint | ✓ |  | 基本分得分 |
| `extra_score` | smallint | ✓ |  | 额外加分 |
| `company_metric_id` | smallint | ✓ |  | 关联的公司指标id |
| `creator` | character varying | ✓ |  | 创建者 |
| `create_time` | timestamp without time zone | ✓ |  | 创建时间 |
| `updater` | character varying | ✓ |  | 更新者 |
| `update_time` | timestamp without time zone | ✓ |  | 更新时间 |
| `deleted` | smallint | ✓ |  | 是否删除 |

---

## sii_company_finance_metric_calculate
**说明**: 企业财务指标计算配置表
**估计行数**: -1
**粒度**: 每行 = 一个计算配置
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_calculate_id_seq'::regclass) | 主键 |
| `company_metric_id` | bigint | ✗ |  | 公司财务指标id |
| `formula` | character varying | ✓ |  | 计算公式 |
| `formula_preview` | character varying | ✓ |  | 计算公式预览 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_check
**说明**: 企业财务指标检查表
**估计行数**: -1
**粒度**: 每行 = 一条检查规则
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_check_id_seq'::regclass) | 主键 |
| `company_metric_id` | bigint | ✗ |  | 公司财务指标id |
| `formula` | character varying | ✓ |  | 验证规则公式 |
| `formula_preview` | character varying | ✓ |  | 验证规则公式预览 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_light
**说明**: 企业财务指标信号灯表
**估计行数**: -1
**粒度**: 每行 = 一条信号灯记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_light_seq'::regclass) | 主键 |
| `fill_id` | bigint | ✗ |  | 填报记录ID |
| `before_light_status` | smallint | ✗ |  | 亮灯状态 |
| `after_light_status` | smallint | ✗ |  | 亮灯状态 |
| `remark` | character varying | ✓ |  | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_risk
**说明**: 企业财务指标风险表
**估计行数**: -1
**粒度**: 每行 = 一条风险记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_risk_seq'::regclass) | 主键 |
| `fill_id` | bigint | ✓ |  | 填报记录ID |
| `start_date` | date | ✓ |  | 开始时间 |
| `remark` | character varying | ✓ |  | 原因 |
| `end_date` | date | ✗ |  | 预计完成时间 |
| `final_end_date` | date | ✓ |  | 实际完成时间 |
| `attachments` | text | ✓ |  | 交付物（附件地址） |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `status` | smallint | ✓ |  | 措施状态(0:待开始、-1:待填报、1:待审批、2:已退回、3:已审批) |
| `sort_no` | smallint | ✓ |  | 排序 |
| `measure` | character varying | ✓ |  | 措施内容 |
| `deliverable_name` | character varying | ✓ |  | 交付物名称 |
| `result_detail_id` | smallint | ✓ |  | 考核结果里程碑id |
| `attachments_name` | character varying | ✓ |  | 附件名称 |
| `dept_detail_id` | smallint | ✓ |  | 部门考核结果id |

---

## sii_company_finance_metric_history_data
**说明**: 企业财务指标历史数据表
**估计行数**: 158
**粒度**: 每行 = 一条历史数据
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_history_data_seq'::regclass) | 主键 |
| `metric_code` | character varying | ✗ |  | 指标编号 |
| `company_id` | integer | ✗ |  | 公司id |
| `year` | integer | ✗ |  | 年份 |
| `last_average` | character varying | ✓ |  | 从22年到去年均值 |
| `last_actual` | character varying | ✓ |  | 去年实际值 |
| `budget_value` | character varying | ✓ |  | 今年预算值 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_company_finance_metric_fill_data_log
**说明**: 企业财务指标填报数据变更日志
**估计行数**: 3,673
**粒度**: 每行 = 一条变更日志
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_data_log_seq'::regclass) | 主键 |
| `fill_id` | bigint | ✗ |  | 填报记录ID |
| `source_type` | character varying | ✗ |  | 填报项类型：FILL_DATA：更新值；BUDGET_DATA：预算值； |
| `source_id` | bigint | ✓ |  | 填报项ID |
| `action_type` | character varying | ✓ |  | 操作类型：SAVE、SUBMIT |
| `company_id` | bigint | ✓ |  | 公司ID |
| `company_name` | character varying | ✓ |  | 公司名称 |
| `year` | integer | ✓ |  | 年份 |
| `month` | integer | ✓ |  | 月份 |
| `main_metric_code` | character varying | ✓ |  | 主指标编号 |
| `main_metric_name` | character varying | ✓ |  | 主指标名称 |
| `metric_code` | character varying | ✓ |  | 指标编号 |
| `metric_name` | character varying | ✓ |  | 指标名称 |
| `metric_value` | character varying | ✓ |  | 指标值 |
| `filler` | character varying | ✓ |  | 填报人 |
| `fill_time` | timestamp without time zone | ✓ |  | 填报时间 |
| `creator` | character varying | ✓ | ''::character varying | 创建人 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 修改人 |
| `update_time` | timestamp without time zone | ✗ | now() | 修改时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✓ | 0 | （待补充） |

---

## sii_company_finance_metric_fill_import_temp
**说明**: 企业财务指标填报导入临时表
**估计行数**: -1
**粒度**: 每行 = 一条导入临时数据
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_company_finance_metric_fill_import_temp_seq'::regclass) | （待补充） |
| `batch_no` | character varying | ✗ |  | （待补充） |
| `company_id` | integer | ✗ |  | （待补充） |
| `company_name` | character varying | ✓ |  | （待补充） |
| `import_month` | character varying | ✗ |  | （待补充） |
| `source_file_name` | character varying | ✓ |  | （待补充） |
| `template_snapshot_json` | text | ✓ |  | （待补充） |
| `parsed_data_json` | text | ✓ |  | （待补充） |
| `validation_errors_json` | text | ✓ |  | （待补充） |
| `status` | character varying | ✗ |  | （待补充） |
| `confirmed_by` | character varying | ✓ |  | （待补充） |
| `confirmed_time` | timestamp without time zone | ✓ |  | （待补充） |
| `creator` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `updater` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `deleted` | smallint | ✗ | 0 | （待补充） |
| `tenant_id` | bigint | ✗ | 0 | （待补充） |

---

## sii_fin_indicator_monthly
**说明**: 财务指标月度数据表
**估计行数**: 1,368
**粒度**: 每行 = 一个指标一个月的数据
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `record_year` | integer | ✗ |  | 记录年份(如2026) |
| `record_period` | character varying | ✗ |  | 填报期间:sii_inv_dict.dict_type=record_period (TARGET目标值, 01~12月份, YEAR全年) |
| `main_income_amount` | numeric | ✓ |  | 主营业务收入(万元) |
| `net_profit_amount` | numeric | ✓ |  | 归母净利润(万元) |
| `operating_cash_flow_amount` | numeric | ✓ |  | 经营性净现金流(万元) |
| `available_cash_amount` | numeric | ✓ |  | 可用货币资金(还原资金集中)(万元) |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `metric_column_settings_json` | text | ✓ |  | 列头数据来源配置 JSON（仅 TARGET 行使用）：{"current":{...},"history":{...}}，与前端 financeMetricSettings 结构一致 |

---

## sii_fin_audit_report
**说明**: 财务审计报告表
**估计行数**: -1
**粒度**: 每行 = 一份审计报告
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `enterprise_id` | integer | ✗ |  | 企业ID |
| `record_year` | integer | ✗ |  | 所属记录年份(如2026) |
| `file_url` | character varying | ✗ |  | 报告附件地址 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |

---

## sii_inv_core_indicator
**说明**: 投资企业核心指标信息表（动态列JSON存储）
**估计行数**: 45
**粒度**: 每行 = 一家企业一年的核心指标
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_inv_core_indicator_id_seq'::regclass) | （待补充） |
| `company_id` | integer | ✗ |  | （待补充） |
| `year` | character varying | ✗ |  | 年份，支持"2020"、"2026计划"等自定义值 |
| `indicator_values` | jsonb | ✗ | '{}'::jsonb | 指标值JSON，格式：{"指标编码1":数值, "指标编码2":数值, ...} |
| `creator_code` | character varying | ✓ |  | （待补充） |
| `creator_name` | character varying | ✓ |  | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ |  | （待补充） |
| `updater_name` | character varying | ✓ |  | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `is_deleted` | smallint | ✓ | 0 | （待补充） |

---

## sii_inv_dict
**说明**: 投资业务数据字典表
**估计行数**: 145
**粒度**: 每行 = 一条字典项
**查询过滤**: `is_deleted = 0`

**补充说明**: 查询有效可选项时通常还要加 `is_enabled = 1`；`selectMaxSortOrder` 这类维护查询只要求未删除。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('inv_dict_id_seq'::regclass) | 主键ID |
| `dict_type` | character varying | ✗ |  | 字典类型 (investment_type, dividend_type, transfer_method) |
| `dict_code` | character varying | ✗ |  | 字典编码 (如: equity_invest) |
| `dict_name` | character varying | ✗ |  | 字典名称 (如: 股权投资) |
| `sort_order` | integer | ✓ | 0 | 排序权重 |
| `is_enabled` | smallint | ✓ | 1 | 启用状态 |
| `ext_json` | jsonb | ✓ |  | 扩展属性 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |

---

## sii_inv_dividend_yearly
**说明**: 历年分红明细表
**估计行数**: 170
**粒度**: 每行 = 一家公司一年的分红记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('inv_dividend_yearly_id_seq'::regclass) | 主键ID |
| `company_id` | bigint | ✗ |  | 企业ID (关联 org_company.company_id) |
| `year` | integer | ✗ |  | 分红年度 |
| `dividend_amount` | numeric | ✗ |  | 分红金额(万元) |
| `dividend_type_code` | character varying | ✓ | 'cash'::character varying | 分红类型: cash-现金, stock-股票 |
| `dividend_date` | date | ✓ |  | 到账日期 |
| `ext_json` | jsonb | ✓ |  | 扩展信息 |
| `remarks` | text | ✓ |  | 备注 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ | 'system'::character varying | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ | 'system'::character varying | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `company_id_inv` | bigint | ✓ |  | 投资方公司ID |
| `company_id_name` | character varying | ✓ |  | 投资方公司名称（谁给我投了资金） |

---

## sii_inv_ledger_yearly
**说明**: 历年追加投资明细表
**估计行数**: 208
**粒度**: 每行 = 一家公司一年的投资记录
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('inv_ledger_yearly_id_seq'::regclass) | 主键ID |
| `company_id` | bigint | ✗ |  | 企业ID (关联 org_company.company_id) |
| `year` | integer | ✗ |  | 投资年度 (YYYY) |
| `investment_amount` | numeric | ✗ | 0.0000 | 当年新增投资总额(万元) |
| `cash_investment` | numeric | ✗ | 0.0000 | 其中: 现金出资额(万元) |
| `non_cash_investment` | numeric | ✗ | 0.0000 | 其中: 非现金出资额(万元) |
| `investment_type_detail_code` | character varying | ✓ |  | 年度投资类型 |
| `investment_date` | date | ✓ |  | 具体投资日期 |
| `project_name` | character varying | ✓ |  | 投资项目名称 |
| `ext_json` | jsonb | ✓ |  | 扩展信息 |
| `remarks` | text | ✓ |  | 备注 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ | 'system'::character varying | 创建人姓名 |
| `create_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ | 'system'::character varying | 更新人姓名 |
| `update_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 更新时间 |
| `company_id_inv` | bigint | ✓ |  | 投资方公司ID |
| `company_id_name` | character varying | ✓ |  | 投资方公司名称（我分红给了哪家工作） |
| `inv_date` | date | ✓ |  | 投资日期 |
| `share_ratio` | numeric | ✓ | 0.0000 | 持股比例 |

---

## inv_project_kpi
**说明**: 重点项目进展 / 重大项目 KPI 明细表
**估计行数**: 34
**粒度**: 每行 = 一个项目里程碑的进展记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `company_id` | integer | ✗ |  | 关联企业ID (关联 sii_org_company.company_id) |
| `project_name` | character varying | ✗ |  | 项目名称/关键指标名 |
| `milestone_content` | text | ✓ |  | 里程碑具体内容 |
| `milestone_status` | character varying | ✓ |  | 状态 (进行中/已完成/滞后/取消) |
| `planned_progress` | numeric | ✓ |  | 计划进度(%) |
| `actual_progress` | numeric | ✓ |  | 实际进度(%) |
| `planned_finish_date` | date | ✓ |  | 计划完成时间 |
| `actual_finish_date` | date | ✓ |  | 实际完成时间 |
| `traffic_light` | character varying | ✓ | '绿灯'::character varying | 风险亮灯 (绿灯/黄灯/红灯) |
| `delay_reason` | text | ✓ |  | 滞后/风险原因说明 |
| `is_deleted` | smallint | ✗ | 0 | 删除标记 0:正常 1:删除 |
| `creator_code` | character varying | ✗ | ''::character varying | 创建人工号 |
| `creator_name` | character varying | ✗ | ''::character varying | 创建人姓名 |
| `create_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✗ | ''::character varying | 更新人工号 |
| `updater_name` | character varying | ✗ | ''::character varying | 更新人姓名 |
| `update_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 更新时间 |
| `indicator_id` | integer | ✓ |  | 关联指标元数据ID (sii_perf_indicator_meta.id) |
| `rule_id` | integer | ✓ |  | 关联考核规则ID (sii_perf_assessment_rule.id) |
| `milestone_id` | integer | ✓ |  | 关联考核里程碑ID (sii_perf_assessment_milestone.id) |

---

## sii_langchao_report
**说明**: 浪潮财务报表定义表
**估计行数**: -1
**粒度**: 每行 = 一张报表定义
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_langchao_report_id_seq'::regclass) | 主键ID |
| `report_code` | character varying | ✗ |  | 报表编码 |
| `report_name` | character varying | ✗ |  | 报表名称 |
| `amount_type` | character varying | ✗ |  | 当前取值金额类型 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_langchao_report_amount_col
**说明**: 浪潮报表金额列配置表
**估计行数**: -1
**粒度**: 每行 = 一列金额配置
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_langchao_report_amount_col_id_seq'::regclass) | （待补充） |
| `report_code` | character varying | ✗ |  | 报表编码 |
| `panel` | character varying | ✗ |  | 面板：LEFT/RIGHT |
| `amount_type` | character varying | ✗ |  | 金额列显示名 |
| `col_num` | integer | ✗ |  | 金额列坐标 |
| `creator` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `updater` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✗ | now() | （待补充） |
| `deleted` | smallint | ✗ | 0 | （待补充） |

---

## sii_langchao_report_item
**说明**: 浪潮报表项目表
**估计行数**: 259
**粒度**: 每行 = 一个报表行项目
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_langchao_report_item_id_seq'::regclass) | （待补充） |
| `report_code` | character varying | ✗ |  | （待补充） |
| `report_name` | character varying | ✗ |  | （待补充） |
| `item_name` | character varying | ✗ |  | 报表项目名 |
| `row_num` | integer | ✗ |  | 项目名所在行坐标 |
| `col_num` | integer | ✗ |  | 项目名所在列坐标 |
| `deleted` | smallint | ✗ | 0 | （待补充） |
| `line_no` | character varying | ✓ |  | 行次（页面展示） |

---

## sii_langchao_report_item_rel
**说明**: 浪潮报表项目与指标关系表
**估计行数**: -1
**粒度**: 每行 = 一条报表-指标关联
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_langchao_report_item_rel_id_seq'::regclass) | 主键ID |
| `metric_code` | character varying | ✗ |  | 指标编码 |
| `metric_name` | character varying | ✗ |  | 指标名称 |
| `report_code` | character varying | ✗ |  | 报表编号 |
| `report_name` | character varying | ✗ |  | 报表名称 |
| `report_item` | character varying | ✗ |  | 报表项目 |
| `row_num` | integer | ✗ |  | 金额坐标行 |
| `col_num` | integer | ✗ |  | 金额坐标列 |
| `status` | smallint | ✗ | 0 | 状态 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## sii_dept_assessment_dimension
**说明**: 部门考核维度定义表
**估计行数**: 227
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `dept_id` | integer | ✗ | 0 | 部门ID |
| `dept_name` | character varying | ✓ |  | 部门名称 (冗余字段，方便直观查询) |
| `year` | integer | ✓ |  | 考核年份 |
| `category_l1_code` | character varying | ✗ |  | 一级分类编码 (维度编码) |
| `category_l1_name` | character varying | ✗ |  | 一级分类名称 (维度名称) |
| `sort_order` | integer | ✓ | 0 | 排序权重 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记：0-正常，1-删除 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✗ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `company_id` | integer | ✗ |  | 公司ID |

---

## sii_dept_assessment_milestone
**说明**: 考核任务里程碑表 (对规则目标的具体拆解节点)
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_dept_assessment_milestone_id_seq'::regclass) | 主键ID |
| `rule_id` | bigint | ✗ |  | 关联考核规则ID (perf_assessment_rule.id) |
| `milestone_name` | character varying | ✗ |  | 里程碑名称 |
| `milestone_desc` | text | ✓ |  | 里程碑详细描述/验收标准（证明材料名称） |
| `start_date` | date | ✓ |  | 计划开始日期 |
| `due_date` | date | ✗ |  | 计划截止日期 |
| `actual_finish_date1` | date | ✓ |  | 实际完成时间 |
| `weight_percent` | numeric | ✓ | 0.00 | 里程碑权重占比 (%) |
| `progress_pct1` | numeric | ✓ | 0.00 | 当前进度 (0-100)里程碑完成情况 |
| `status1` | smallint | ✓ | 0 | 执行状态枚举:{ key: 0, value: '未开始' }, { key: 1, value: '待填报' },{ key: 2, value: '待审核' },{ key: 3, value: '已审核' },

---

## sii_dept_assessment_milestone_remark
**说明**: 里程碑拆分备注表
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_dept_assessment_milestone_remark_id_seq'::regclass) | 主键ID |
| `milestone_id` | bigint | ✓ |  | 指标ID(实际为rule_id) |
| `content` | text | ✗ |  | 备注内容 |
| `author_id` | bigint | ✓ |  | 作者用户ID |
| `author_name` | character varying | ✓ |  | 作者姓名（冗余，避免关联查询） |
| `company_name` | character varying | ✓ |  | 所属公司名称（冗余，避免关联查询） |
| `creator` | character varying | ✓ |  | 创建者 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `deleted` | smallint | ✓ | 0 | 是否删除（0-未删除 1-已删除） |
| `tenant_id` | bigint | ✓ | 0 | 租户编号 |
| `indicators_milestone_id` | bigint | ✓ |  | 里程碑id（指标审批使用） |
| `assessment_indicators_results_id` | integer | ✓ |  | 考核指标结果id(sii_perf_assessment_result) |
| `assessment_milestone_results_id` | integer | ✓ |  | 考核里程碑结果id(sii_perf_assessment_result_detail) |

---

## sii_dept_assessment_result
**说明**: 考核结果主表 (规则层级，存储最终评分和亮灯状态)
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_dept_assessment_result_id_seq'::regclass) | 主键ID |
| `batch_no` | character varying | ✓ |  | 考核批次号 (如: 2025_Q1) |
| `rule_id` | bigint | ✗ |  | 关联考核规则ID (perf_assessment_rule.id) |
| `target_company_id` | bigint | ✗ |  | 被考核公司ID |
| `total_score` | numeric | ✓ | 0.00 | 规则最终得分 |
| `traffic_light_status` | smallint | ✓ |  | 亮灯状态枚举: 0-绿灯(完成), 1-黄灯(偏差), 2-红灯(滞后) |
| `ai_score_logic` | text | ✓ |  | AI评分依据 (解释为何给出该分数的逻辑链) |
| `ai_light_logic` | text | ✓ |  | AI亮灯依据 |
| `ai_suggestion` | text | ✓ |  | AI改进建议 |
| `data_snapshot` | jsonb | ✓ |  | 数据快照 (封存评分时的状态) |
| `audit_status` | smallint | ✓ | 0 | 完成情况状态: 0-未调整, 1-已调整, 2-已变更 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `milestone_completion_explanation` | character varying | ✓ |  | 指标完成情况 |
| `milestone_completion_explanation_note` | character varying | ✓ |  | 指标完成情况备注 |
| `progress_pct` | numeric | ✓ |  | 当前指标的进度% |

---

## sii_dept_assessment_result_detail
**说明**: 考核结果明细表 (里程碑层级，用于查看具体哪个节点拖了后腿)
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_dept_assessment_result_detail_id_seq'::regclass) | 主键ID |
| `result_id` | bigint | ✓ |  | 关联结果主表ID (perf_assessment_result.id)--作废 |
| `milestone_id` | bigint | ✗ |  | 关联里程碑ID |
| `milestone_name` | character varying | ✓ |  | 里程碑名称 (快照) |
| `progress_pct` | numeric | ✓ |  | 计算时的进度%（里程碑当前的进度） |
| `contribute_score` | numeric | ✓ | 0.00 | 该里程碑贡献得分 |
| `milestone_light_status` | smallint | ✓ |  | 里程碑亮灯: 0-绿, 1-黄, 2-红 |
| `ai_score_logic` | text | ✓ |  | AI算分依据 |
| `ai_light_logic` | text | ✓ |  | AI亮灯依据 |
| `linked_risk_ids` | jsonb | ✓ |  | 关联风险单ID列表 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `milestone_completion_status` | character varying | ✓ |  | 里程碑完成情况 |
| `approver_name` | character varying | ✓ |  | 审批人 |
| `approval_time` | timestamp without time zone | ✓ |  | 审批时间 |
| `write_person` | character varying | ✓ |  | 填报人 |
| `write_time` | timestamp without time zone | ✓ |  | 填报日期 |
| `milestone_completion_status_note` | character varying | ✓ |  | 完成情况备注 |
| `proof_files_note` | character varying | ✓ |  | 交付物备注 |
| `progress_pct_note` | character varying | ✓ |  | 实际里程碑进度备注 |
| `actual_finish_date_note` | character varying | ✓ |  | 实际完成时间备注 |
| `attachment` | character varying | ✓ |  | 里程碑审批附件 |
| `attachment_name` | character varying | ✓ |  | 附件名称 |
| `calculation_content` | character varying | ✓ |  | 单月计算内容 |
| `calculation_results` | character varying | ✓ |  | 单月计算结果 |
| `return_note` | character varying | ✓ |  | 流程退回备注 |
| `actual_finish_date` | date | ✓ |  | 实际完成时间 |
| `status` | smallint | ✓ | 0 | 执行状态枚举:{ key: 0, value: '未开始' }, { key: 1, value: '待填报' },{ key: 2, value: '待审核' },{ key: 3, value: '已审核' },

---

## sii_dept_assessment_rule
**说明**: 考核规则配置表 (定义年度目标值及算分逻辑)
**估计行数**: 183
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_dept_assessment_rule_id_seq'::regclass) | 主键ID |
| `year` | integer | ✗ |  | 归属年度 |
| `indicator_code` | character varying | ✗ |  | 关联指标编码 (perf_indicator_meta) |
| `company_id` | bigint | ✗ | 0 | 公司ID |
| `target_company_id` | bigint | ✓ |  | 被考核对象ID |
| `org_code` | character varying | ✓ |  | 主体代码 |
| `related_org_code` | character varying | ✓ |  | 被考核对象代码 |
| `org_level` | smallint | ✓ |  | 公司级别 |
| `target_val` | character varying | ✓ |  | 目标数值 (如: 36.00) |
| `target_unit` | character varying | ✓ |  | 目标单位 (CNY_YI-亿元, CNY_WAN-万元, PCT-百分比) |
| `base_score` | numeric | ✓ | 0.00 | 基础分/权重 |
| `max_score` | numeric | ✓ | 0.00 | 最高封顶得分(加分最高值) |
| `bonus_score` | numeric | ✓ | 0.00 | 最大加分值 |
| `rule_content` | text | ✓ |  | 考核规则全文 |
| `scoring_logic_type` | character varying | ✓ |  | 评分逻辑类型 (LINEAR-线性, STEP-阶梯, VETO-否决) |
| `calculation_formula` | character varying | ✓ |  | 计算公式 |
| `data_type` | smallint | ✓ | 1 | 数据类型（1:数值，2:比值，） |
| `audit_status` | smallint | ✓ | 0 | 审核状态 |
| `sort_order` | integer | ✓ | 100 | 排序权重 |
| `version` | integer | ✓ | 1 | 版本号 |
| `is_active` | smallint | ✓ | 1 | 启用状态 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `is_included_in_assessment` | smallint | ✓ | 1 | 是否纳入企业考核 (1-是, 0-否) |
| `is_milestone_breakdown` | smallint | ✓ | 0 | 是否拆解里程碑 (1-是, 0-否) |
| `indicator_classification` | smallint | ✓ | 1 | 指标分类(实例): 1-考核指标，2-其他关注指标 (源自meta默认，可单独配置) |
| `maintain_method` | smallint | ✓ | 1 | 维护方式(实例): 1-各公司自行维护，2-信投本部维护 (源自meta默认，可单独配置) |
| `milestone_light_status` | smallint | ✓ |  | 里程碑亮灯: 0-绿, 1-黄, 2-红(hlc--临时) |
| `alert_rules` | jsonb | ✓ |  | 预警规则JSON配置（丁思凡） |
| `business_desc` | character varying | ✓ |  | 业务描述 |
| `data_classification` | smallint | ✓ |  | 数据分类：1-更新值，2-预填值(源自meta默认，可单独配置) |
| `is_alert_indicator` | smallint | ✓ |  | 指标属性：1-预警指标，0-非预警指标(源自meta默认，可单独配置) |
| `data_kind` | smallint | ✓ |  | 数据分类/类型  1 原始数据 2 计算数据(源自meta默认，可单独配置) |
| `unit` | character varying | ✓ |  | 默认单位 (如: 分, 万元, %)(源自meta默认，可单独配置) |
| `status` | smallint | ✓ | 0 | 状态（0-默认状态，1-固化为最终版） |
| `ref_indicator_id` | bigint | ✓ |  | 引用的财务指标id(fan) |
| `ref_company_id` | bigint | ✓ |  | 引用的公司id(fan) |
| `dept_id` | bigint | ✓ |  | 考核部门 |
| `target_dept_id` | bigint | ✓ |  | 被考核部门 |
| `is_ref` | smallint | ✓ | 0 | 是否关联指标 |
| `ref_data` | jsonb | ✓ |  | 引用的具体数据 |
| `assessment_methods` | character varying | ✓ |  | 考核方法 |

---

## sii_perf_assessment_completion_record
**说明**: sii_perf_assessment_completion_record
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_perf_assessment_completion_record_id_seq'::regclass) | （待补充） |
| `result_id` | bigint | ✗ |  | 指标考核记录id |
| `completion_status_statement` | text | ✗ |  | 完成情况说明 |
| `creator_name` | character varying | ✗ |  | 创建人姓名 |
| `department_name` | character varying | ✗ |  | 部门名称 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `deleted` | smallint | ✓ | 0 | 是否删除（0-未删除 1-已删除） |
| `department_id` | integer | ✓ |  | 部门id |

---

## sii_perf_assessment_milestone
**说明**: 考核任务里程碑表 (对规则目标的具体拆解节点)
**估计行数**: 38
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_perf_assessment_milestone_id_seq'::regclass) | 主键ID |
| `rule_id` | bigint | ✗ |  | 关联考核规则ID (perf_assessment_rule.id) |
| `milestone_name` | character varying | ✗ |  | 里程碑名称 |
| `milestone_desc` | text | ✓ |  | 里程碑详细描述/验收标准（证明材料名称） |
| `start_date` | date | ✓ |  | 计划开始日期 |
| `due_date` | date | ✗ |  | 计划截止日期 |
| `actual_finish_date1` | date | ✓ |  | 实际完成时间 |
| `weight_percent` | numeric | ✓ | 0.00 | 里程碑权重占比 (%) |
| `progress_pct1` | numeric | ✓ | 0.00 | 当前进度 (0-100)里程碑完成情况 |
| `status1` | smallint | ✓ | 0 | 执行状态枚举:{ key: 0, value: '未开始' }, { key: 1, value: '待填报' },{ key: 2, value: '待审核' },{ key: 3, value: '已审核' },

---

## sii_perf_assessment_milestone_remark
**说明**: 里程碑拆分备注表
**估计行数**: 2
**粒度**: (考核评估相关)
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('strategic_milestone_remark_seq'::regclass) | 主键ID |
| `milestone_id` | bigint | ✓ |  | 指标ID(实际为rule_id) |
| `content` | text | ✗ |  | 备注内容 |
| `author_id` | bigint | ✓ |  | 作者用户ID |
| `author_name` | character varying | ✓ |  | 作者姓名（冗余，避免关联查询） |
| `company_name` | character varying | ✓ |  | 所属公司名称（冗余，避免关联查询） |
| `creator` | character varying | ✓ |  | 创建者 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `deleted` | smallint | ✓ | 0 | 是否删除（0-未删除 1-已删除） |
| `tenant_id` | bigint | ✓ | 0 | 租户编号 |
| `indicators_milestone_id` | bigint | ✓ |  | 里程碑id（指标审批使用） |
| `assessment_indicators_results_id` | integer | ✓ |  | 考核指标结果id(sii_perf_assessment_result) |
| `assessment_milestone_results_id` | integer | ✓ |  | 考核里程碑结果id(sii_perf_assessment_result_detail) |

---

## sii_perf_assessment_result
**说明**: 考核结果主表 (规则层级，存储最终评分和亮灯状态)
**估计行数**: 108
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_perf_assessment_result_id_seq'::regclass) | 主键ID |
| `batch_no` | character varying | ✓ |  | 考核批次号 (如: 2025_Q1) |
| `rule_id` | bigint | ✗ |  | 关联考核规则ID (perf_assessment_rule.id) |
| `target_company_id` | bigint | ✗ |  | 被考核公司ID |
| `total_score` | numeric | ✓ | 0.00 | 规则最终得分 |
| `traffic_light_status` | smallint | ✓ |  | 亮灯状态枚举: 0-绿灯(完成), 1-黄灯(偏差), 2-红灯(滞后) |
| `ai_score_logic` | text | ✓ |  | AI评分依据 (解释为何给出该分数的逻辑链) |
| `ai_light_logic` | text | ✓ |  | AI亮灯依据 |
| `ai_suggestion` | text | ✓ |  | AI改进建议 |
| `data_snapshot` | jsonb | ✓ |  | 数据快照 (封存评分时的状态) |
| `audit_status` | smallint | ✓ | 0 | 完成情况状态: 0-未调整, 1-已调整, 2-已变更 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `milestone_completion_explanation` | character varying | ✓ |  | 指标完成情况 |
| `milestone_completion_explanation_note` | character varying | ✓ |  | 指标完成情况备注 |
| `progress_pct` | numeric | ✓ |  | 当前指标的进度% |

---

## sii_perf_assessment_result_detail
**说明**: 考核结果明细表 (里程碑层级，用于查看具体哪个节点拖了后腿)
**估计行数**: -1
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_perf_assessment_result_detail_id_seq'::regclass) | 主键ID |
| `result_id` | bigint | ✓ |  | 关联结果主表ID (perf_assessment_result.id)--作废 |
| `milestone_id` | bigint | ✗ |  | 关联里程碑ID |
| `milestone_name` | character varying | ✓ |  | 里程碑名称 (快照) |
| `progress_pct` | numeric | ✓ |  | 计算时的进度%（里程碑当前的进度） |
| `contribute_score` | numeric | ✓ | 0.00 | 该里程碑贡献得分 |
| `milestone_light_status` | smallint | ✓ |  | 里程碑亮灯: 0-绿, 1-黄, 2-红 |
| `ai_score_logic` | text | ✓ |  | AI算分依据 |
| `ai_light_logic` | text | ✓ |  | AI亮灯依据 |
| `linked_risk_ids` | jsonb | ✓ |  | 关联风险单ID列表 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `milestone_completion_status` | character varying | ✓ |  | 里程碑完成情况 |
| `approver_name` | character varying | ✓ |  | 审批人 |
| `approval_time` | timestamp without time zone | ✓ |  | 审批时间 |
| `write_person` | character varying | ✓ |  | 填报人 |
| `write_time` | timestamp without time zone | ✓ |  | 填报日期 |
| `milestone_completion_status_note` | character varying | ✓ |  | 完成情况备注 |
| `proof_files_note` | character varying | ✓ |  | 交付物备注 |
| `progress_pct_note` | character varying | ✓ |  | 实际里程碑进度备注 |
| `actual_finish_date_note` | character varying | ✓ |  | 实际完成时间备注 |
| `attachment` | character varying | ✓ |  | 里程碑审批附件 |
| `attachment_name` | character varying | ✓ |  | 附件名称 |
| `calculation_content` | character varying | ✓ |  | 单月计算内容 |
| `calculation_results` | character varying | ✓ |  | 单月计算结果 |
| `return_note` | character varying | ✓ |  | 流程退回备注 |
| `actual_finish_date` | date | ✓ |  | 实际完成时间 |
| `status` | smallint | ✓ | 0 | 执行状态枚举:{ key: 0, value: '未开始' }, { key: 1, value: '待填报' },{ key: 2, value: '待审核' },{ key: 3, value: '已审核' },

---

## sii_perf_assessment_rule
**说明**: 考核规则配置表 (定义年度目标值及算分逻辑)
**估计行数**: 279
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_perf_assessment_rule_id_seq'::regclass) | 主键ID |
| `year` | integer | ✗ |  | 归属年度 |
| `indicator_code` | character varying | ✗ |  | 关联指标编码 (perf_indicator_meta) |
| `company_id` | bigint | ✗ | 0 | 公司ID |
| `target_company_id` | bigint | ✓ |  | 被考核对象ID |
| `org_code` | character varying | ✓ |  | 主体代码 |
| `related_org_code` | character varying | ✓ |  | 被考核对象代码 |
| `org_level` | smallint | ✓ |  | 公司级别 |
| `target_val` | character varying | ✓ |  | 目标数值 (如: 36.00) |
| `target_unit` | character varying | ✓ |  | 目标单位 (CNY_YI-亿元, CNY_WAN-万元, PCT-百分比) |
| `base_score` | numeric | ✓ | 0.00 | 基础分/权重 |
| `max_score` | numeric | ✓ | 0.00 | 最高封顶得分(加分最高值) |
| `bonus_score` | numeric | ✓ | 0.00 | 最大加分值 |
| `rule_content` | text | ✓ |  | 考核规则全文 |
| `scoring_logic_type` | character varying | ✓ |  | 评分逻辑类型 (LINEAR-线性, STEP-阶梯, VETO-否决) |
| `calculation_formula` | character varying | ✓ |  | 计算公式 |
| `data_type` | smallint | ✓ | 0 | 数据类型 |
| `audit_status` | smallint | ✓ | 0 | 审核状态 |
| `sort_order` | integer | ✓ | 100 | 排序权重 |
| `version` | integer | ✓ | 1 | 版本号 |
| `is_active` | smallint | ✓ | 1 | 启用状态 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `is_included_in_assessment` | smallint | ✓ | 1 | 是否纳入企业考核 (1-是, 0-否) |
| `is_milestone_breakdown` | smallint | ✓ | 0 | 是否拆解里程碑 (1-是, 0-否) |
| `indicator_classification` | smallint | ✓ | 1 | 指标分类(实例): 1-考核指标，2-其他关注指标 (源自meta默认，可单独配置) |
| `maintain_method` | smallint | ✓ | 1 | 维护方式(实例): 1-各公司自行维护，2-信投本部维护 (源自meta默认，可单独配置) |
| `milestone_light_status` | smallint | ✓ |  | 里程碑亮灯: 0-绿, 1-黄, 2-红(hlc--临时) |
| `alert_rules` | jsonb | ✓ |  | 预警规则JSON配置（丁思凡） |
| `business_desc` | character varying | ✓ |  | 业务描述 |
| `data_classification` | smallint | ✓ |  | 数据分类：1-更新值，2-预填值(源自meta默认，可单独配置) |
| `is_alert_indicator` | smallint | ✓ |  | 指标属性：1-预警指标，0-非预警指标(源自meta默认，可单独配置) |
| `data_kind` | smallint | ✓ |  | 数据分类/类型  1 原始数据 2 计算数据(源自meta默认，可单独配置) |
| `unit` | character varying | ✓ |  | 默认单位 (如: 分, 万元, %)(源自meta默认，可单独配置) |
| `status` | smallint | ✓ | 0 | 状态（0-默认状态，1-固化为最终版） |
| `ref_indicator_id` | bigint | ✓ |  | 引用的财务指标id(fan) |
| `ref_company_id` | bigint | ✓ |  | 引用的公司id(fan) |

---

## sii_perf_indicator_meta
**说明**: 考核指标元数据表 (绩效指标定义)
**估计行数**: 86
**粒度**: (考核评估相关)
**查询过滤**: `is_deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_perf_indicator_meta_id_seq'::regclass) | 主键ID |
| `indicator_code` | character varying | ✗ |  | 指标唯一编码 |
| `indicator_name` | character varying | ✗ |  | 指标名称 |
| `category_l1_code` | character varying | ✓ |  | 一级分类编码 |
| `category_l1_name` | character varying | ✓ |  | 一级分类名称 (如: 主要经营指标) |
| `dept_in_charge` | character varying | ✓ |  | 归口考核部门 |
| `default_weight` | numeric | ✓ | 0.00 | 默认分值/权重 |
| `bonus_score` | numeric | ✓ | 0.00 | 指标加分项上限 |
| `is_veto` | smallint | ✓ | 0 | 是否为一票否决项: 1-是, 0-否 |
| `sort_order` | integer | ✓ | 100 | 排序权重 |
| `is_active` | smallint | ✓ | 1 | 启用状态 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `data_type` | smallint | ✓ | 1 | 数据值类型:sii_inv_dict.dict_type=data_type |
| `source_type` | smallint | ✓ | 1 | 数据来源:sii_inv_dict.dict_type=source_type |
| `frequency` | character varying | ✓ | 'monthly'::character varying | 更新频率: 0-一次性,  1-月，3-季度，12-年 |
| `alert_rules` | jsonb | ✓ |  | 预警规则JSON配置 |
| `business_desc` | text | ✓ |  | 业务口径定义 |
| `is_alert_indicator` | smallint | ✓ | 1 | 指标属性：1-预警指标，0-非预警指标 |
| `data_classification` | smallint | ✓ | 1 | 数据分类：1-更新值，2-预填值 |
| `indicator_classification` | smallint | ✓ | 1 | 指标分类：1-考核指标，2-其他关注指标 |
| `maintain_method` | smallint | ✓ | 1 | 维护方式：1-各公司自行维护，2-信投本部维护 |
| `alarm_option` | smallint | ✓ | 2 | 告警选择：1-通用告警一致，2-自定义 |
| `indicator_alias` | character varying | ✓ |  | 指标同义词 (逗号分隔，用于增强AI识别用户口语) |
| `semantic_tags` | jsonb | ✓ |  | 语义标签 (如: ["考核得分", "一票否决"]) |
| `embedding_ref_id` | character varying | ✓ |  | 向量库关联ID (用于RAG检索) |
| `format_mask` | character varying | ✓ | '#,##0.00'::character varying | 建议显示格式 (用于前端或图表标签) |
| `time_accumulation` | smallint | ✓ | 1 | 时间属性: 1-时期数(可累加), 2-时点数(取期末值) |
| `polarity` | smallint | ✓ | 1 | 指标极性: 1=正向(高好), -1=负向(低好), 0=中性 |
| `calc_formula` | text | ✓ |  | 机器执行公式 (如: ${NET_PROFIT_ACTUAL}/${NET_PROFIT_TARGET}*100) |
| `calc_desc` | text | ✓ |  | 自然语言公式描述 |
| `dependency_codes` | jsonb | ✓ |  | 依赖指标Code列表 (JSON数组，用于构建归因树) |
| `data_kind` | smallint | ✓ | 1 | 数据分类/类型  1 原始数据 2 计算数据 |
| `unit` | character varying | ✓ |  | 默认单位 (如: 分, 万元, %) |
| `ref_indicator_id` | bigint | ✓ |  | 引用的财务指标id(fan) |
| `ref_company_id` | bigint | ✓ |  | 引用的公司id(fan) |

---

## sii_dept_indicator_meta
**说明**: 部门指标元数据表
**估计行数**: 76
**粒度**: 每行 = 一个部门指标定义
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ | nextval('sii_dept_indicator_meta_id_seq'::regclass) | 主键ID |
| `indicator_code` | character varying | ✗ |  | 指标唯一编码 |
| `indicator_name` | character varying | ✗ |  | 指标名称 |
| `category_l1_code` | character varying | ✓ |  | 一级分类编码 |
| `category_l1_name` | character varying | ✓ |  | 一级分类名称 (如: 主要经营指标) |
| `dept_in_charge` | character varying | ✓ |  | 归口考核部门 |
| `default_weight` | numeric | ✓ | 0.00 | 默认分值/权重 |
| `bonus_score` | numeric | ✓ | 0.00 | 指标加分项上限 |
| `is_veto` | smallint | ✓ | 0 | 是否为一票否决项: 1-是, 0-否 |
| `sort_order` | integer | ✓ | 100 | 排序权重 |
| `is_active` | smallint | ✓ | 1 | 启用状态 |
| `is_deleted` | smallint | ✓ | 0 | 删除标记 |
| `creator_code` | character varying | ✓ |  | 创建人工号 |
| `creator_name` | character varying | ✓ |  | 创建人姓名 |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 创建时间 |
| `updater_code` | character varying | ✓ |  | 更新人工号 |
| `updater_name` | character varying | ✓ |  | 更新人姓名 |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | 更新时间 |
| `data_type` | smallint | ✓ | 1 | 数据值类型:sii_inv_dict.dict_type=data_type |
| `source_type` | smallint | ✓ | 1 | 数据来源:sii_inv_dict.dict_type=source_type |
| `frequency` | character varying | ✓ | 'monthly'::character varying | 更新频率: 0-一次性,  1-月，3-季度，12-年 |
| `alert_rules` | jsonb | ✓ |  | 预警规则JSON配置 |
| `business_desc` | text | ✓ |  | 业务口径定义 |
| `is_alert_indicator` | smallint | ✓ | 1 | 指标属性：1-预警指标，0-非预警指标 |
| `data_classification` | smallint | ✓ | 1 | 数据分类：1-更新值，2-预填值 |
| `indicator_classification` | smallint | ✓ | 1 | 指标分类：1-考核指标，2-其他关注指标 |
| `maintain_method` | smallint | ✓ | 1 | 维护方式：1-各公司自行维护，2-信投本部维护 |
| `alarm_option` | smallint | ✓ | 2 | 告警选择：1-通用告警一致，2-自定义 |
| `indicator_alias` | character varying | ✓ |  | 指标同义词 (逗号分隔，用于增强AI识别用户口语) |
| `semantic_tags` | jsonb | ✓ |  | 语义标签 (如: ["考核得分", "一票否决"]) |
| `embedding_ref_id` | character varying | ✓ |  | 向量库关联ID (用于RAG检索) |
| `format_mask` | character varying | ✓ | '#,##0.00'::character varying | 建议显示格式 (用于前端或图表标签) |
| `time_accumulation` | smallint | ✓ | 1 | 时间属性: 1-时期数(可累加), 2-时点数(取期末值) |
| `polarity` | smallint | ✓ | 1 | 指标极性: 1=正向(高好), -1=负向(低好), 0=中性 |
| `calc_formula` | text | ✓ |  | 机器执行公式 (如: ${NET_PROFIT_ACTUAL}/${NET_PROFIT_TARGET}*100) |
| `calc_desc` | text | ✓ |  | 自然语言公式描述 |
| `dependency_codes` | jsonb | ✓ |  | 依赖指标Code列表 (JSON数组，用于构建归因树) |
| `data_kind` | smallint | ✓ | 1 | 数据分类/类型  1 原始数据 2 计算数据 |
| `unit` | character varying | ✓ |  | 默认单位 (如: 分, 万元, %) |
| `ref_indicator_id` | bigint | ✓ |  | 引用的财务指标id(fan) |
| `ref_company_id` | bigint | ✓ |  | 引用的公司id(fan) |

---

## sii_sys_file_upload_log
**说明**: 统一文件上传日志表
**估计行数**: 271
**粒度**: 每行 = 一次文件上传
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | integer | ✗ |  | 主键ID |
| `business_table` | character varying | ✗ |  | 关联业务表名 |
| `business_id` | integer | ✗ |  | 关联业务表主键ID |
| `file_name` | character varying | ✗ |  | 文件原始名称 |
| `file_url` | character varying | ✗ |  | 文件存储地址 |
| `file_size` | bigint | ✓ |  | 文件大小(字节) |
| `file_ext` | character varying | ✓ |  | 文件扩展名 |
| `is_deleted` | smallint | ✗ | 0 | （待补充） |
| `creator_code` | character varying | ✓ | ''::character varying | （待补充） |
| `creator_name` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `updater_code` | character varying | ✓ | ''::character varying | （待补充） |
| `updater_name` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | CURRENT_TIMESTAMP | （待补充） |
| `archive_status` | smallint | ✓ |  | 附件状态归档状态：0-无需归档，1-待归档，2-处理中，3-归档成功，4-归档失败 |
| `archive_source_bucket` | character varying | ✓ |  | 归档源桶 |
| `archive_target_bucket` | character varying | ✓ |  | 归档目标桶 |
| `archive_retry_count` | bigint | ✓ |  | 归档重试次数 |
| `archive_time` | date | ✓ |  | 归档完成时间 |
| `archive_error` | character varying | ✓ |  | 最近一次归档错误 |

---

## sii_alarm_light_adjust_record
**说明**: 预警灯调整记录表
**估计行数**: -1
**粒度**: 每行 = 一次调整记录
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_alarm_light_adjust_record_id_seq'::regclass) | 主键ID |
| `before_status` | character varying | ✗ |  | 调整前状态 |
| `after_status` | character varying | ✗ |  | 调整后状态 |
| `adjust_person` | character varying | ✓ |  | 调整人 |
| `adjust_time` | timestamp without time zone | ✓ |  | 调整时间 |
| `adjust_reason` | character varying | ✓ |  | 调整原因 |
| `creator` | character varying | ✓ | ''::character varying | （待补充） |
| `create_time` | timestamp without time zone | ✓ | now() | （待补充） |
| `updater` | character varying | ✓ | ''::character varying | （待补充） |
| `update_time` | timestamp without time zone | ✓ | now() | （待补充） |
| `deleted` | smallint | ✓ | 0 | （待补充） |
| `milestone_id` | integer | ✓ |  | 里程碑ID |
| `indicators_id` | integer | ✓ |  | 指标id |
| `assessment_indicators_results_id` | integer | ✓ |  | 考核指标结果id |
| `assessment_milestone_results_id` | integer | ✓ |  | 考核里程碑结果id |

---

## sii_user_org_company_scope
**说明**: 用户可访问企业公司范围表
**估计行数**: 1
**粒度**: 每行 = 一条用户-公司范围
**查询过滤**: 无固定强制过滤；查询时仍需按业务语义限定公司、年份、月份或状态。

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('sii_user_org_company_scope_seq'::regclass) | 主键ID |
| `user_id` | bigint | ✗ |  | 用户ID |
| `sii_org_company_id` | bigint | ✗ |  | 业务公司ID |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## system_users
**说明**: 系统用户表
**估计行数**: 58
**粒度**: 每行 = 一个用户
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_users_seq'::regclass) | 用户ID |
| `username` | character varying | ✗ |  | 用户账号 |
| `password` | character varying | ✗ | ''::character varying | 密码 |
| `nickname` | character varying | ✗ |  | 用户昵称 |
| `remark` | character varying | ✓ | NULL::character varying | 备注 |
| `dept_id` | bigint | ✓ |  | 部门ID |
| `post_ids` | character varying | ✓ | NULL::character varying | 岗位编号数组 |
| `email` | character varying | ✓ | ''::character varying | 用户邮箱 |
| `mobile` | character varying | ✓ | ''::character varying | 手机号码 |
| `sex` | smallint | ✓ | 0 | 用户性别 |
| `avatar` | character varying | ✓ | ''::character varying | 头像地址 |
| `status` | smallint | ✗ | 0 | 帐号状态（0正常 1停用） |
| `login_ip` | character varying | ✓ | ''::character varying | 最后登录IP |
| `login_date` | timestamp without time zone | ✓ |  | 最后登录时间 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |
| `enterprise_id` | bigint | ✓ |  | 所属企业ID |
| `org_dept_id` | bigint | ✓ |  | 组织架构部门 ID |

---

## system_dept
**说明**: 部门表
**估计行数**: 9
**粒度**: 每行 = 一个部门
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_dept_seq'::regclass) | 部门id |
| `name` | character varying | ✗ | ''::character varying | 部门名称 |
| `parent_id` | bigint | ✗ | 0 | 父部门id |
| `sort` | integer | ✗ | 0 | 显示顺序 |
| `leader_user_id` | bigint | ✓ |  | 负责人 |
| `phone` | character varying | ✓ | NULL::character varying | 联系电话 |
| `email` | character varying | ✓ | NULL::character varying | 邮箱 |
| `status` | smallint | ✗ |  | 部门状态（0正常 1停用） |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |

---

## system_post
**说明**: 岗位信息表
**估计行数**: 4
**粒度**: 每行 = 一个岗位
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- 查询启用岗位时增加 `status = 0`，避免把停用岗位带入用户信息或权限分析。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_post_seq'::regclass) | 岗位ID |
| `code` | character varying | ✗ |  | 岗位编码 |
| `name` | character varying | ✗ |  | 岗位名称 |
| `sort` | integer | ✗ |  | 显示顺序 |
| `status` | smallint | ✗ |  | 状态（0正常 1停用） |
| `remark` | character varying | ✓ | NULL::character varying | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |

---

## system_user_post
**说明**: 用户岗位关联表
**估计行数**: 2
**粒度**: 每行 = 一条用户-岗位关系
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- 通过 `system_users.id = system_user_post.user_id` 和 `system_user_post.post_id = system_post.id` 解析用户岗位。
- JOIN 前先确认本表粒度，避免把用户、角色、岗位多对多关系直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_user_post_seq'::regclass) | id |
| `user_id` | bigint | ✗ | 0 | 用户ID |
| `post_id` | bigint | ✗ | 0 | 岗位ID |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |

---

## system_dict_data
**说明**: 字典数据表
**估计行数**: 715
**粒度**: 每行 = 一条字典数据
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_dict_data_seq'::regclass) | 字典编码 |
| `sort` | integer | ✗ | 0 | 字典排序 |
| `label` | character varying | ✗ | ''::character varying | 字典标签 |
| `value` | character varying | ✗ | ''::character varying | 字典键值 |
| `dict_type` | character varying | ✗ | ''::character varying | 字典类型 |
| `status` | smallint | ✗ | 0 | 状态（0正常 1停用） |
| `color_type` | character varying | ✓ | ''::character varying | 颜色类型 |
| `css_class` | character varying | ✓ | ''::character varying | css 样式 |
| `remark` | character varying | ✓ | NULL::character varying | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## system_dict_type
**说明**: 字典类型表
**估计行数**: 123
**粒度**: 每行 = 一种字典类型
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_dict_type_seq'::regclass) | 字典主键 |
| `name` | character varying | ✗ | ''::character varying | 字典名称 |
| `type` | character varying | ✗ | ''::character varying | 字典类型 |
| `status` | smallint | ✗ | 0 | 状态（0正常 1停用） |
| `remark` | character varying | ✓ | NULL::character varying | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `deleted_time` | timestamp without time zone | ✓ |  | 删除时间 |

---

## system_role
**说明**: 角色信息表
**估计行数**: 24
**粒度**: 每行 = 一个角色
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_role_seq'::regclass) | 角色ID |
| `name` | character varying | ✗ |  | 角色名称 |
| `code` | character varying | ✗ |  | 角色权限字符串 |
| `sort` | integer | ✗ |  | 显示顺序 |
| `data_scope` | smallint | ✗ | 1 | 数据范围 |
| `data_scope_dept_ids` | character varying | ✗ | ''::character varying | 数据范围（指定部门数组） |
| `status` | smallint | ✗ |  | 角色状态（0正常 1停用） |
| `type` | smallint | ✗ |  | 角色类型 |
| `remark` | character varying | ✓ | NULL::character varying | 备注 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |
| `enterprise_scope` | smallint | ✗ | 4 | 企业数据范围 |
| `enterprise_scope_enterprise_ids` | character varying | ✗ | ''::character varying | 企业数据范围（指定企业数组） |
| `org_dept_scope` | smallint | ✗ | 1 | 组织架构部门数据范围 |
| `org_dept_scope_dept_ids` | character varying | ✗ | ''::character varying | 组织架构部门数据范围（指定组织架构部门数组） |

---

## system_menu
**说明**: 菜单权限表
**估计行数**: 388
**粒度**: 每行 = 一个菜单或权限节点
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_menu_seq'::regclass) | 菜单ID |
| `name` | character varying | ✗ |  | 菜单名称 |
| `permission` | character varying | ✗ | ''::character varying | 权限标识 |
| `type` | smallint | ✗ |  | 菜单类型 |
| `sort` | integer | ✗ | 0 | 显示顺序 |
| `parent_id` | bigint | ✗ | 0 | 父菜单ID |
| `path` | character varying | ✓ | ''::character varying | 路由地址 |
| `icon` | character varying | ✓ | '#'::character varying | 菜单图标 |
| `component` | character varying | ✓ | NULL::character varying | 组件路径 |
| `component_name` | character varying | ✓ | NULL::character varying | 组件名 |
| `status` | smallint | ✗ | 0 | 菜单状态 |
| `visible` | boolean | ✗ | true | 是否可见 |
| `keep_alive` | boolean | ✗ | true | 是否缓存 |
| `always_show` | boolean | ✗ | true | 是否总是显示 |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## system_role_menu
**说明**: 角色菜单关联表
**估计行数**: 1,629
**粒度**: 每行 = 一条角色-菜单关系
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- `PermissionServiceImpl` 通过本表解析角色拥有的菜单权限，关联 `system_role.id` 与 `system_menu.id`。
- JOIN 前先确认本表粒度，避免把一个角色的多个菜单权限误当成角色数量。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_role_menu_seq'::regclass) | 自增编号 |
| `role_id` | bigint | ✗ |  | 角色ID |
| `menu_id` | bigint | ✗ |  | 菜单ID |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |

---

## system_tenant
**说明**: 租户表
**估计行数**: 3
**粒度**: 每行 = 一个租户
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_tenant_seq'::regclass) | 租户编号 |
| `name` | character varying | ✗ |  | 租户名 |
| `contact_user_id` | bigint | ✓ |  | 联系人的用户编号 |
| `contact_name` | character varying | ✗ |  | 联系人 |
| `contact_mobile` | character varying | ✓ | NULL::character varying | 联系手机 |
| `status` | smallint | ✗ | 0 | 租户状态（0正常 1停用） |
| `websites` | character varying | ✓ | ''::character varying | 绑定域名数组 |
| `package_id` | bigint | ✗ |  | 租户套餐编号 |
| `expire_time` | timestamp without time zone | ✗ |  | 过期时间 |
| `account_count` | integer | ✗ |  | 账号数量 |
| `creator` | character varying | ✗ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## system_tenant_package
**说明**: 租户套餐表
**估计行数**: -1
**粒度**: 每行 = 一个租户套餐
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- 查询可用套餐时增加 `status = 0`；租户通过 `system_tenant.package_id = system_tenant_package.id` 关联套餐。
- JOIN 前先确认本表粒度，避免把租户和套餐配置误当作同一粒度。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_tenant_package_seq'::regclass) | 套餐编号 |
| `name` | character varying | ✗ |  | 套餐名 |
| `status` | smallint | ✗ | 0 | 租户状态（0正常 1停用） |
| `remark` | character varying | ✓ | ''::character varying | 备注 |
| `menu_ids` | character varying | ✗ |  | 关联的菜单编号 |
| `creator` | character varying | ✗ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✗ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✗ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |

---

## system_user_role
**说明**: 用户角色关联表
**估计行数**: 47
**粒度**: 每行 = 一条用户-角色关系
**查询过滤**: `deleted = 0`

**代码口径**:
- 仅使用本表作为当前项目业务表；不要替换为同名备份表、copy 表、旧汇总表或实验表。
- JOIN 前先确认本表粒度，避免把明细表和配置表直接相乘。

| 字段 | 类型 | 可空 | 默认值 | 说明 |
|:---|:---|:---|:---|:---|
| `id` | bigint | ✗ | nextval('system_user_role_seq'::regclass) | 自增编号 |
| `user_id` | bigint | ✗ |  | 用户ID |
| `role_id` | bigint | ✗ |  | 角色ID |
| `creator` | character varying | ✓ | ''::character varying | 创建者 |
| `create_time` | timestamp without time zone | ✓ | now() | 创建时间 |
| `updater` | character varying | ✓ | ''::character varying | 更新者 |
| `update_time` | timestamp without time zone | ✓ | now() | 更新时间 |
| `deleted` | smallint | ✗ | 0 | 是否删除 |
| `tenant_id` | bigint | ✗ | 0 | 租户编号 |
