# Product Requirements Document — Family Finance Intelligence

**Version:** 1.0 (MVP baseline)  
**Product:** Family Finance Intelligence (FFI)  
**Market:** Vietnam first; extensible internationally  
**Platforms:** Web, Android, iOS  
**Deployment:** Cloud-first  
**AI strategy:** Hybrid — deterministic financial calculation + classical ML + LLM orchestration

## 1. Product summary

FFI is a personal and household financial planning platform. Users enter or import their own financial data; the platform validates it, calculates financial indicators, forecasts cash flow when sufficient history exists, tests scenarios, supports goal-based planning, and preserves versioned analysis sessions for review. The platform is decision-support software; the user remains the decision maker.

## 2. Vision and outcomes

**Vision:** Make high-quality household financial planning understandable and actionable for individuals and families.

**User outcomes:**
- Understand income, expenses, assets, liabilities, net worth and liquidity.
- See a transparent view of financial resilience and its drivers.
- Set measurable goals and estimate the required savings path.
- Compare what-if scenarios before making major commitments.
- Track planned versus actual outcomes over time.
- Reopen a past analysis with the data and model version used at that time.

**Business outcomes:** Activation, recurring use, retained analysis history, goal progress and willingness to pay for advanced planning.

## 3. Personas

1. **Individual planner:** manages personal income, spending, debt and savings.
2. **Household owner:** creates a shared household workspace and invites family members.
3. **Household contributor:** enters permitted records and tracks shared goals.
4. **Read-only family member:** reviews agreed financial summaries without editing source records.
5. **Future professional user:** with explicit authorization, helps a client review a plan. Not in MVP.

## 4. Scope

### MVP (first usable release)
- Household workspace (demo currently uses one seeded household).
- Manual entry for income/expense transactions, assets, liabilities and goals.
- Dashboard with income, expenses, net cash flow, savings rate and net worth.
- Basic liquidity runway and debt-payment-to-income indicators.
- Explainable rule-based recommendations.
- Deterministic what-if scenario calculator.
- Save immutable analysis snapshots and reopen history.
- CSV import/export, PDF reporting, authentication, household sharing and production security are next increments.

### Full-platform roadmap
- Multi-user identity, household invitations and RBAC.
- CSV/XLSX import with mapping, deduplication and validation.
- Budgeting, recurring transactions and actual-vs-budget analysis.
- Goal planning, debt repayment strategies and retirement planning.
- Time-series forecasting with confidence intervals and model monitoring.
- Anomaly detection with user-confirmed labels.
- LLM assistant with tool calling, grounded retrieval and citations to user data.
- Native mobile clients (Expo/React Native) sharing the same API.
- Notifications, scheduled reviews and secure exports.
- Optional integrations with banks/providers only after consent, security review and legal assessment.

## 5. Functional requirements

| ID | Requirement | Priority | Acceptance criteria |
|---|---|---|---|
| F-01 | Create personal/household profile | P0 | A household has a unique ID, base currency and members |
| F-02 | Record income and expenses | P0 | Valid positive amount, category, date and type persist and appear in list |
| F-03 | Manage assets and liabilities | P0 | Values, categories, liquidity/debt terms persist and affect net worth |
| F-04 | Dashboard | P0 | Totals reconcile to source records and show reporting period |
| F-05 | Financial health indicators | P0 | Each indicator exposes formula, inputs and limitations |
| F-06 | Goals | P0 | Target, current amount, target date and progress are visible |
| F-07 | Scenario simulation | P0 | User can change income/expense assumptions and see deterministic result |
| F-08 | Analysis history | P0 | Save immutable source snapshot, metrics, recommendations and timestamp |
| F-09 | Reopen prior analysis | P1 | User can retrieve exact snapshot and output for a session |
| F-10 | Import/export | P1 | CSV import validates rows; export is downloadable |
| F-11 | Authentication/RBAC | P0 before public launch | User can only access authorized household records |
| F-12 | AI assistant | P1 | LLM uses approved tools; no unsupported numeric claims |
| F-13 | ML forecasts | P2 | Forecast only when data sufficiency gate passes; report backtest metrics |
| F-14 | Mobile apps | P2 | Android/iOS clients use same versioned API |

## 6. Non-functional requirements

- **Security:** TLS in transit, encryption at rest, managed secrets, Argon2id password hashing, MFA option, RBAC, household-level authorization, audit logs, rate limiting and tested backups.
- **Privacy:** explicit consent, purpose limitation, data export/deletion workflows, retention policy, no model training on identifiable user data by default.
- **Reliability:** database migrations, automated backups, health checks, structured logs and restore drills.
- **Performance:** common dashboard API target under 1 second at MVP scale; background processing for expensive simulations/imports.
- **Accessibility:** responsive layouts, keyboard access, contrast and clear number/date formatting.
- **Explainability:** every computed metric records formula/version, input period and missing-data caveats.
- **Reproducibility:** analysis sessions pin data snapshot, calculation version and ML model version.

## 7. Financial calculation definitions

- Net cash flow = recognized income − recognized expenses for a selected period.
- Savings rate = net cash flow / income × 100; undefined when income is zero.
- Net worth = assets − liabilities; asset valuation date must be visible.
- Liquid runway = high-liquidity assets / average monthly expenses. MVP currently uses the selected aggregate expense total as a simple proxy; production version must normalize to monthly periods and exclude one-off costs where possible.
- Debt payment-to-income = recurring monthly debt payments / recurring monthly income × 100. It is not a lender's DTI definition unless all debt obligations and income are captured.
- Health score: MVP heuristic only, not a credit score, regulated rating or universal benchmark. It must be recalibrated and validated before consumer-facing claims.

## 8. AI/ML policy

- Deterministic calculation engine is the source of truth for money and ratios.
- LLM may explain results, ask for missing context and call whitelisted calculation tools; it must not invent amounts or execute transactions.
- Forecasts require data-quality and minimum-history gates; sparse data falls back to transparent rules/scenarios.
- Evaluate forecasting using chronological backtesting (MAE/RMSE and calibrated prediction intervals where appropriate).
- Evaluate anomaly detection with user feedback and false-positive monitoring.
- Track prompt, tool, model and feature versions. Do not use household data to train shared models without separate lawful basis and explicit opt-in.

## 9. Analytics / product KPIs

Activation: % completing profile and first valid data entry.  
Value realization: % completing first analysis and creating a goal.  
Retention: weekly/monthly returning households.  
Engagement: analyses per active household, goal updates, scenario runs.  
Outcome tracking: actual-vs-plan savings, debt balance change, emergency-fund coverage change.  
Trust: data correction rate, export/delete completion, support incidents, forecast error.

## 10. Release plan

- **Release 0.1:** local runnable demo, seeded sample data, CRUD for transactions/assets/liabilities/goals, dashboard, deterministic scenario, history snapshots.
- **Release 0.2:** authentication, household membership, RBAC, migrations, CSV import/export, tests and cloud deployment.
- **Release 0.3:** budgets, recurring records, goal contribution schedules, report generation and mobile app shell.
- **Release 0.4:** forecasting/anomaly ML with backtesting and monitoring.
- **Release 1.0:** governed LLM assistant, privacy/security review, operational readiness and public beta.

## 11. Out of scope for MVP

Bank credential collection, automatic payment execution, investment product recommendations, credit scoring, insurance underwriting, tax/legal advice, and autonomous financial actions.

## 12. Risks and mitigations

- Incomplete or inconsistent user-entered data → validation, completeness indicators and explicit assumptions.
- False confidence from ML/LLM → confidence display, abstention gates, deterministic source of truth and human approval.
- Sensitive household information → privacy-by-design, least privilege and security review.
- Small data volume → baseline formulas first; no deep learning until justified.
- Regulatory scope creep → legal review before personalized investment advice, financial product distribution or regulated services in Vietnam.
