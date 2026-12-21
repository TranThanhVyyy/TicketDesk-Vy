# Evidence index

| Evidence | Location | What it proves | Limitation |
|---|---|---|---|
| Source and tests | `source/backend/apps/` | Django/DRF business code | Review still required |
| Weekly reports | `docs/weekly/WEEK_01.md` … `WEEK_10.md` | Actual work/revision mapping | W1–3 include inherited context |
| Personal features | `docs/features/ACTIVITY_TIMELINE.md`, `TICKET_REOPEN.md`, `SAVED_FILTERS.md` | Three new features and policies | No independent approval |
| Performance | `docs/testing/WEEK05_BENCHMARK.json` | PostgreSQL 10k query measurement | Local single run |
| Browser | `docs/evidence/screenshots/` + `MANIFEST.json` | Real local desktop/mobile renders | Not production/browser matrix |
| CI | GitHub Actions links in PRs | Ubuntu checks and artifacts | Publish skipped on PRs |
| Review | `docs/CODE_REVIEW_RESULTS.md` | Honest self-review findings | Mentor/peer review absent |
| Safety | `docs/testing/DATABASE_SAFETY.md` | Backup/restore evidence | Backup files are local ignored artifacts |
