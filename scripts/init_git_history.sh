#!/usr/bin/env bash
# Creates a clean, logical commit history under YOUR git identity (git config user.name / user.email).
# Run once inside an empty clone:  bash scripts/init_git_history.sh   (commits use today's date - history is not back-dated)
set -euo pipefail
cd "$(dirname "$0")/.."
git rev-parse --git-dir >/dev/null 2>&1 || git init -q -b main
c() { msg="$1"; shift; git add -- "$@" 2>/dev/null || true; git diff --cached --quiet || git commit -q -m "$msg"; }
c "chore: repo scaffold (README, license, gitignore, requirements)" README.md LICENSE .gitignore requirements.txt docker-compose.yml
c "docs: architecture, data model and dictionary" docs/architecture.md docs/data-model.md docs/data-dictionary.md docs/assets
c "feat(sql): ETL framework, staging and star-schema DDL" sql/00_create_database.sql sql/01_framework.sql sql/02_staging.sql sql/02b_source_synonyms.sql sql/03_dw_schema.sql
c "feat(sql): dimension/fact transforms and loaders" sql/transforms sql/05_etl_dim_date.sql sql/06_etl_dimensions.sql sql/07_etl_facts.sql sql/08_etl_orchestration.sql
c "feat(sql): data-quality gate, reporting views, security map, agent job" sql/04_security.sql sql/09_dq_checks.sql sql/10_rpt_views.sql sql/11_sql_agent_job.sql
c "feat(adf): metadata-driven extract, master pipeline, trigger" adf scripts/deploy_adf.ps1 docs/etl-and-adf.md
c "feat(powerbi): Power Query, TMDL semantic model, RLS roles" powerbi/power-query powerbi/EnterpriseBI.SemanticModel powerbi/EnterpriseBI.pbip powerbi/dax
c "feat(powerbi): 8-page PBIR report and theme" powerbi/EnterpriseBI.Report powerbi/theme docs/report-spec.md
c "test: pandas baselines, DuckDB transform tests, SQL Server and DAX suites" tests tools/compute_baselines.py tools/harness.py tools/aw_loader.py
c "build: generators, validators and CI" tools .github scripts
c "docs: guides, presentation, reflections template" docs
git log --oneline | head -20
