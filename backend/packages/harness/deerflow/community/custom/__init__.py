"""User-added community tools (nl2sql, db_query, sql_review, data_analysis, docx_export).

This subpackage is intentionally a namespace for project-specific tool bundles.
Each tool lives in its own module and is registered in the project ``config.yaml``
under ``tools:`` with ``use: deerflow.community.custom.<name>.tools:<tool_var>``.
"""
