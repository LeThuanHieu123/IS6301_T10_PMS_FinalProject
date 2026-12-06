# ERD (sinh bởi tools/erd.py từ model ORM, không sửa tay)

```mermaid
erDiagram
  achievement_feed {
    INTEGER id PK
    VARCHAR goal_sheet_id
    VARCHAR kpi_code
    VARCHAR phase
    NUMERIC value
    VARCHAR source
    DATETIME recorded_at
    DATETIME synced_at
  }
  appraisal_cycle {
    INTEGER id PK
    VARCHAR cycle_code
    VARCHAR cycle_name
    TEXT description
    VARCHAR org_code FK
    DATE start_date
    DATE end_date
    VARCHAR cloned_from
    INTEGER cloned_from_id FK
    INTEGER appraisal_year
    VARCHAR policy_code FK
    DATETIME policy_fixed_at
    DATE goal_deadline
    DATE my_start_date
    DATE goal_lock_date
    DATE my_self_due
    DATE my_l1_due
    DATE my_close_date
    DATE ye_start_date
    DATE ye_self_due
    DATE ye_l1_due
    DATE norm_start
    DATE publish_start
    VARCHAR status
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  appraisal_policy {
    VARCHAR policy_code PK
    VARCHAR policy_name
    TEXT description
    INTEGER appraisal_year
    NUMERIC self_weight
    NUMERIC l1_weight
    INTEGER self_ext_max_days
    DATE l1_late_last_date
    INTEGER goal_lock_days
    INTEGER goal_resubmit_days
    VARCHAR cloned_from
    VARCHAR is_active
    VARCHAR created_by FK
    DATETIME created_at
    VARCHAR updated_by FK
    DATETIME updated_at
    INTEGER version
    TEXT change_reason
  }
  appraisal_policy_campus {
    VARCHAR policy_code PK
    VARCHAR org_code PK
  }
  appraisal_policy_version {
    INTEGER id PK
    VARCHAR policy_code FK
    INTEGER version
    JSON values
    TEXT change_reason
    VARCHAR saved_by
    DATE biz_date
    DATETIME biz_at
  }
  audit_log {
    INTEGER id PK
    VARCHAR entity
    VARCHAR entity_key
    VARCHAR event
    VARCHAR from_status
    VARCHAR to_status
    VARCHAR actor_emp
    VARCHAR actor_role
    VARCHAR on_behalf_of
    TEXT reason
    DATE biz_date
    DATETIME biz_at
    DATETIME real_at
  }
  campus_request {
    VARCHAR req_code PK
    VARCHAR template_code FK
    VARCHAR org_code FK
    INTEGER cycle_id FK
    INTEGER base_version
    JSON change_lines
    JSON proposal
    TEXT note
    VARCHAR requested_by FK
    DATETIME requested_at
    VARCHAR status_before
    VARCHAR status
    VARCHAR reviewed_by
    DATETIME reviewed_at
    TEXT review_comment
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  campus_snapshot {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR org_code FK
    INTEGER base_version
    JSON content
    TEXT reason
    VARCHAR created_by
    DATETIME created_at
  }
  campus_template {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR org_code FK
    INTEGER cycle_id FK
    INTEGER carried_snapshot_id FK
    INTEGER base_version
    VARCHAR status
    VARCHAR status_before_request
    JSON override_lines
    INTEGER current_snapshot_id FK
    INTEGER revision
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  comment_attachment {
    INTEGER id PK
    INTEGER feedback_id FK
    VARCHAR file_name
    VARCHAR mime_type
    INTEGER size_bytes
    VARCHAR uploaded_by FK
    DATETIME uploaded_at
    BLOB content
  }
  comment_reaction {
    INTEGER id PK
    INTEGER feedback_id FK
    VARCHAR emp_code FK
    VARCHAR reaction
    DATETIME reacted_at
  }
  department {
    VARCHAR dept_code PK
    VARCHAR dept_name
    VARCHAR used_at
    VARCHAR status
  }
  designation {
    VARCHAR designation_code PK
    VARCHAR name_en
    VARCHAR name_vn
    VARCHAR dept_code FK
    VARCHAR employee_category
    VARCHAR pms_eligible
  }
  employee {
    VARCHAR emp_code PK
    VARCHAR full_name
    VARCHAR work_email
    VARCHAR org_code FK
    VARCHAR dept_code FK
    VARCHAR designation_code FK
    VARCHAR reports_to FK
    VARCHAR functional_manager FK
    VARCHAR team
    VARCHAR backup_resource FK
    VARCHAR status
  }
  feedback {
    INTEGER feedback_id PK
    VARCHAR goal_sheet_id FK
    VARCHAR kpi_code FK
    VARCHAR phase
    VARCHAR from_emp_code FK
    VARCHAR from_role
    VARCHAR on_behalf_of FK
    TEXT content
    DATETIME created_at
    INTEGER parent_id FK
    INTEGER reply_to_id FK
  }
  goal_line {
    VARCHAR goal_sheet_id PK
    VARCHAR kpi_code PK
    VARCHAR kra_code FK
    VARCHAR kra_name
    VARCHAR kpi_name
    INTEGER kra_order
    INTEGER kpi_order
    NUMERIC kra_weight
    NUMERIC weight_in_kra
    NUMERIC target
    VARCHAR unit
    VARCHAR progress_type
    VARCHAR direction
    VARCHAR cumulative
    VARCHAR auto_rating
    JSON rubric
    DATETIME rubric_viewed_at
    NUMERIC my_self_achievement
    NUMERIC my_l1_achievement
    NUMERIC ye_self_achievement
    NUMERIC ye_l1_achievement
    VARCHAR my_self_ach_edited
    VARCHAR my_l1_ach_edited
    VARCHAR ye_self_ach_edited
    VARCHAR ye_l1_ach_edited
    VARCHAR my_self_level
    VARCHAR my_l1_level
    VARCHAR ye_self_level
    VARCHAR ye_l1_level
    NUMERIC ye_kpi_score
  }
  goal_sheet {
    VARCHAR goal_sheet_id PK
    INTEGER cycle_id FK
    VARCHAR cycle_code
    VARCHAR emp_code FK
    VARCHAR template_code FK
    VARCHAR l1_emp_code FK
    VARCHAR calibration_pool FK
    VARCHAR status
    VARCHAR source_version
    INTEGER source_snapshot_id FK
    INTEGER previous_snapshot_id FK
    VARCHAR exception_reason
    DATE goal_due
    DATETIME goal_submitted_at
    VARCHAR goal_submitted_by
    DATE reapplied_at
    DATE resubmit_due
    INTEGER revision
    DATE self_due_date
    TEXT self_ext_reason
    VARCHAR self_ext_by
    VARCHAR self_missing
    VARCHAR my_incomplete
    VARCHAR l1_missing
    VARCHAR my_l1_submitted_by
    DATETIME my_self_submitted_at
    DATETIME my_l1_submitted_at
    VARCHAR ye_l1_submitted_by
    NUMERIC ye_self_score
    NUMERIC ye_l1_score
    NUMERIC pre_norm_score
    VARCHAR pre_norm_level
    NUMERIC norm_pct
    NUMERIC final_score
    VARCHAR final_level
    DATE published_date
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  guideline_distribution {
    VARCHAR level_code PK
    NUMERIC standard_share
    NUMERIC tolerance
  }
  hrms_change {
    INTEGER id PK
    VARCHAR changeset
    VARCHAR emp_code
    VARCHAR field
    VARCHAR old_value
    VARCHAR new_value
    DATE biz_date
    DATETIME biz_at
  }
  job_run {
    INTEGER id PK
    VARCHAR job_code
    DATE run_date
    INTEGER affected
    DATETIME real_at
  }
  kpi {
    VARCHAR kpi_code PK
    VARCHAR kra_code FK
    VARCHAR kpi_name
    TEXT description
    VARCHAR unit
    VARCHAR progress_type
    VARCHAR direction
    VARCHAR cumulative
    NUMERIC target
    VARCHAR achievement_input
    VARCHAR data_source
    VARCHAR status
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  kpi_attachment {
    INTEGER attachment_id PK
    VARCHAR goal_sheet_id FK
    VARCHAR kpi_code FK
    VARCHAR phase
    VARCHAR side
    VARCHAR file_name
    VARCHAR file_type
    INTEGER file_size
    VARCHAR uploaded_by FK
    DATETIME uploaded_at
    BLOB content
  }
  kra {
    VARCHAR kra_code PK
    VARCHAR kra_name
    TEXT description
    VARCHAR status
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  normalization_level {
    VARCHAR level_code PK
    VARCHAR name
    NUMERIC pct
    INTEGER sort
  }
  normalization_record {
    INTEGER norm_id PK
    INTEGER cycle_id FK
    VARCHAR cycle_code
    VARCHAR scope_type
    VARCHAR pool_or_emp
    VARCHAR level_code FK
    VARCHAR suggested_level
    VARCHAR reason
    INTEGER round_no
    VARCHAR applied_by FK
    VARCHAR status
  }
  normalization_setting {
    INTEGER id PK
    INTEGER min_pool_size
  }
  normalization_setting_snapshot {
    INTEGER cycle_id PK
    JSON guideline
    INTEGER min_pool_size
    DATETIME saved_at
    VARCHAR saved_by FK
  }
  notification {
    INTEGER id PK
    VARCHAR recipient_emp
    VARCHAR event_code
    VARCHAR title
    TEXT body
    VARCHAR link
    DATE biz_date
    DATETIME biz_at
    DATETIME read_at
  }
  notification_setting {
    VARCHAR event_code PK
    VARCHAR enabled
    VARCHAR template
    JSON offset_days
    JSON recipients
    VARCHAR updated_by FK
    DATETIME updated_at
  }
  org_unit {
    VARCHAR org_code PK
    VARCHAR org_name
    VARCHAR org_type
    VARCHAR parent_org_code FK
    VARCHAR city
    VARCHAR school_level
    VARCHAR status
  }
  rating_scale {
    VARCHAR level_code PK
    INTEGER points
    VARCHAR label
    NUMERIC default_from
    NUMERIC default_to
    VARCHAR default_description
  }
  review_summary {
    INTEGER id PK
    VARCHAR goal_sheet_id FK
    VARCHAR phase
    VARCHAR side
    TEXT achievements
    TEXT strengths
    TEXT challenges
    TEXT improvements
    TEXT action_plan
    VARCHAR saved_by FK
    VARCHAR on_behalf_of FK
    DATETIME saved_at
  }
  role {
    VARCHAR role_code PK
    VARCHAR role_name
    VARCHAR short
  }
  rubric_line {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR kpi_code FK
    VARCHAR scope
    VARCHAR level_code FK
    VARCHAR enabled
    NUMERIC range_from
    NUMERIC range_to
    VARCHAR description
    VARCHAR is_default_range
    VARCHAR is_default_desc
  }
  system_clock {
    INTEGER id PK
    DATE today
  }
  template {
    VARCHAR template_code PK
    VARCHAR template_name
    TEXT description
    INTEGER version
    VARCHAR status
    VARCHAR published_by FK
    DATE published_date
    VARCHAR revoked_by FK
    DATETIME revoked_at
    TEXT revoke_reason
    INTEGER revision
    VARCHAR rubric_status
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  template_applicable_campus {
    VARCHAR template_code PK
    VARCHAR org_code PK
  }
  template_designation {
    VARCHAR template_code PK
    VARCHAR designation_code PK
  }
  template_kpi_line {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR kpi_code FK
    VARCHAR kra_code FK
    NUMERIC weight_in_kra
    NUMERIC effective_weight
    NUMERIC target
    VARCHAR auto_rating
    VARCHAR rubric_status
  }
  template_kra_line {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR kra_code FK
    NUMERIC kra_weight
    INTEGER sort_order
  }
  template_rubric_line {
    INTEGER id PK
    VARCHAR template_code FK
    VARCHAR level_code FK
    VARCHAR enabled
    NUMERIC range_from
    NUMERIC range_to
    VARCHAR description
    VARCHAR is_default_range
    VARCHAR is_default_desc
  }
  template_version {
    INTEGER id PK
    VARCHAR template_code FK
    INTEGER version
    JSON content
    DATETIME published_at
    VARCHAR published_by FK
  }
  user_account {
    VARCHAR username PK
    VARCHAR emp_code FK
    VARCHAR status
    TEXT note
    VARCHAR created_by
    DATETIME created_at
    VARCHAR updated_by
    DATETIME updated_at
  }
  user_account_campus {
    VARCHAR username PK
    VARCHAR org_code PK
  }
  user_account_role {
    VARCHAR username PK
    VARCHAR role_code PK
  }
  appraisal_cycle ||--o{ appraisal_cycle : cloned_from_id
  org_unit ||--o{ appraisal_cycle : org_code
  appraisal_policy ||--o{ appraisal_cycle : policy_code
  employee ||--o{ appraisal_policy : created_by
  employee ||--o{ appraisal_policy : updated_by
  org_unit ||--o{ appraisal_policy_campus : org_code
  appraisal_policy ||--o{ appraisal_policy_campus : policy_code
  appraisal_policy ||--o{ appraisal_policy_version : policy_code
  appraisal_cycle ||--o{ campus_request : cycle_id
  org_unit ||--o{ campus_request : org_code
  employee ||--o{ campus_request : requested_by
  template ||--o{ campus_request : template_code
  org_unit ||--o{ campus_snapshot : org_code
  template ||--o{ campus_snapshot : template_code
  campus_snapshot ||--o{ campus_template : carried_snapshot_id
  campus_snapshot ||--o{ campus_template : current_snapshot_id
  appraisal_cycle ||--o{ campus_template : cycle_id
  org_unit ||--o{ campus_template : org_code
  template ||--o{ campus_template : template_code
  feedback ||--o{ comment_attachment : feedback_id
  employee ||--o{ comment_attachment : uploaded_by
  employee ||--o{ comment_reaction : emp_code
  feedback ||--o{ comment_reaction : feedback_id
  department ||--o{ designation : dept_code
  employee ||--o{ employee : backup_resource
  department ||--o{ employee : dept_code
  designation ||--o{ employee : designation_code
  employee ||--o{ employee : functional_manager
  org_unit ||--o{ employee : org_code
  employee ||--o{ employee : reports_to
  employee ||--o{ feedback : from_emp_code
  goal_sheet ||--o{ feedback : goal_sheet_id
  kpi ||--o{ feedback : kpi_code
  employee ||--o{ feedback : on_behalf_of
  feedback ||--o{ feedback : parent_id
  feedback ||--o{ feedback : reply_to_id
  goal_sheet ||--o{ goal_line : goal_sheet_id
  kpi ||--o{ goal_line : kpi_code
  kra ||--o{ goal_line : kra_code
  org_unit ||--o{ goal_sheet : calibration_pool
  appraisal_cycle ||--o{ goal_sheet : cycle_id
  employee ||--o{ goal_sheet : emp_code
  employee ||--o{ goal_sheet : l1_emp_code
  campus_snapshot ||--o{ goal_sheet : previous_snapshot_id
  campus_snapshot ||--o{ goal_sheet : source_snapshot_id
  template ||--o{ goal_sheet : template_code
  rating_scale ||--o{ guideline_distribution : level_code
  kra ||--o{ kpi : kra_code
  goal_sheet ||--o{ kpi_attachment : goal_sheet_id
  kpi ||--o{ kpi_attachment : kpi_code
  employee ||--o{ kpi_attachment : uploaded_by
  employee ||--o{ normalization_record : applied_by
  appraisal_cycle ||--o{ normalization_record : cycle_id
  normalization_level ||--o{ normalization_record : level_code
  appraisal_cycle ||--o{ normalization_setting_snapshot : cycle_id
  employee ||--o{ normalization_setting_snapshot : saved_by
  employee ||--o{ notification_setting : updated_by
  org_unit ||--o{ org_unit : parent_org_code
  goal_sheet ||--o{ review_summary : goal_sheet_id
  employee ||--o{ review_summary : on_behalf_of
  employee ||--o{ review_summary : saved_by
  kpi ||--o{ rubric_line : kpi_code
  rating_scale ||--o{ rubric_line : level_code
  template ||--o{ rubric_line : template_code
  employee ||--o{ template : published_by
  employee ||--o{ template : revoked_by
  org_unit ||--o{ template_applicable_campus : org_code
  template ||--o{ template_applicable_campus : template_code
  designation ||--o{ template_designation : designation_code
  template ||--o{ template_designation : template_code
  kpi ||--o{ template_kpi_line : kpi_code
  template_kra_line ||--o{ template_kpi_line : kra_code
  template ||--o{ template_kpi_line : template_code
  template_kra_line ||--o{ template_kpi_line : template_code
  kra ||--o{ template_kra_line : kra_code
  template ||--o{ template_kra_line : template_code
  rating_scale ||--o{ template_rubric_line : level_code
  template ||--o{ template_rubric_line : template_code
  employee ||--o{ template_version : published_by
  template ||--o{ template_version : template_code
  employee ||--o{ user_account : emp_code
  org_unit ||--o{ user_account_campus : org_code
  user_account ||--o{ user_account_campus : username
  role ||--o{ user_account_role : role_code
  user_account ||--o{ user_account_role : username
```
