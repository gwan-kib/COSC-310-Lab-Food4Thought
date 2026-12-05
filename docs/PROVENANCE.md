# AI provenance

This is Food4Thought's shared record of generative AI contributions to project artifacts.

Record AI use when it affects work included in the project, including code, tests, documentation, diagrams, API specifications, and adopted design decisions. Interactions that do not affect an artifact need no entry; minor autocomplete that does not meaningfully affect work normally needs none. When in doubt, record it. A single artifact may have multiple entries for different contributions. Labels on every Git commit are not required.

## Labels

Use exactly one label per entry, based on AI's role rather than how much its output was edited.

| Label | Meaning |
| --- | --- |
| `AI-GENERATED` | AI produced content or a substantial part of it that was used or adapted. |
| `AI-ASSISTED` | AI supplied ideas, explanations, alternatives, or guidance; the student created the final content. |
| `AI-REVISED` | The student created the original work; AI later substantially changed, refactored, or rewrote it. |
| `NO-AI` | No generative AI produced or influenced the work described. |

Students remain responsible for understanding, validating, testing, correcting, and explaining submitted work. Git authorship and agent verification do not establish student review or understanding. The review-status field below is a repository convention for tracking that distinction, in addition to the guide's required fields.

On 2026-10-13, Gwantana Kiboigo confirmed that all team members have looked through their own sections. The updated individual-review statuses below record his report. This confirmation does not assert new test runs, formal peer approvals, or demonstration readiness; historical validation results retain their original context.

## Entry template

Copy this template for each relevant contribution. Replace placeholders with evidence; explicitly identify unknown facts and outstanding checks. Link a PR or commit when practical, adding it later if the work is still local.

```markdown
### Entry N: Contribution title

- Student(s): Name(s) or known project identity; state any attribution awaiting confirmation.
- Artifact: Affected file(s), diagram, specification, or design decision.
- Label: One guide-defined label.
- AI tool: Tool used; do not guess model/version details.
- Purpose: What the tool was used for.
- Influence: How the output affected the project artifact.
- Validation: Checks actually performed and results; distinguish reported historical checks and remaining gaps.
- PR or commit: Relevant link when practical, or local/uncommitted status.
- Student review status: Confirmed review or explicit pending status; do not infer approval.
```

## Recorded contributions

Historical entries below transfer the disclosures previously in `CONTRIBUTING.md` and [PR #1](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/1). The documentation commit groups work performed on more than one date. These entries describe contributions, not a label for every commit. `AI-GENERATED` reflects recorded Codex drafting/creation; the earlier informal wording “AI-assisted” was not a classification under the newly supplied guide.

### Entry 1: Initial repository workflow documentation

- Student(s): Gwantana Kiboigo (`gwan-kib`), recorded author of the linked commit; Gwantana confirmed responsibility for this historical entry on 2026-09-24. No other participating students are established by the available evidence.
- Artifact: `AGENTS.md`, `CONTRIBUTING.md`, `docs/TESTING.md`, `.github/ISSUE_TEMPLATE/user-story.md`, `.github/ISSUE_TEMPLATE/technical-task.md`, `.github/ISSUE_TEMPLATE/bug.md`, and `.github/PULL_REQUEST_TEMPLATE.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: On 2026-09-15, draft repository guidance from user-supplied project briefs and separate agent behaviour from team engineering workflow.
- Influence: Codex drafted the initial instructions and reorganized them into the seven documentation/template files. No application code or tests were generated.
- Validation: The retained assistance record reports checks of the seven documents, relative links, Markdown fences, whitespace, issue-template metadata, and `git diff --check`. During issue #9, the commit inventory and previous disclosure were inspected to verify scope. Historical checks were not rerun against the original working tree.
- PR or commit: [Project-planning commit 6826e6c](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/6826e6c191328dee82e66a83395ce735b66ad4e5), committed 2026-09-18 (America/Vancouver).
- Student review status: Confirmed by Gwantana Kiboigo on 2026-09-24 through explicit instruction to update his pending provenance review confirmations. No separate peer approval of this historical documentation change is asserted.

### Entry 2: Test-first workflow and M0 documentation

- Student(s): Gwantana Kiboigo (`gwan-kib`), recorded author of the linked commit; Gwantana confirmed the historical attribution and responsibility on 2026-09-24.
- Artifact: `AGENTS.md`, `CONTRIBUTING.md`, `docs/TESTING.md`, `docs/milestones/M0.md`, `README.md`, and the three issue templates and PR template under `.github/`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: On 2026-09-18, document the supplied test-first workflow, AI/provenance policy, and M0 foundational-gate requirements, with navigation links.
- Influence: Codex updated workflow documentation/templates and added the M0 checkpoint and documentation links, building on the earlier generated documentation. No application code or tests were generated. The README changes are included in the linked planning commit; Gwantana confirmed the historical attribution on 2026-09-24.
- Validation: The previous `CONTRIBUTING.md` disclosure reports documentation-content and local-link checks. During issue #9, the planning commit and README diff were inspected. No application test results are claimed for these documentation changes.
- PR or commit: [Project-planning commit 6826e6c](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/6826e6c191328dee82e66a83395ce735b66ad4e5).
- Student review status: Confirmed by Gwantana Kiboigo on 2026-09-24 through explicit instruction to update his pending provenance review confirmations.

### Entry 3: Initial Python development scaffold

- Student(s): Gwantana Kiboigo (`gwan-kib`), PR #1 author and implementation-commit author; Gwantana confirmed responsibility for this generated scaffold on 2026-09-24.
- Artifact: `.gitignore`, `requirements.txt`, `.github/workflows/ci.yml`, `app/main.py`, `app/__init__.py`, `app/api/__init__.py`, `app/api/routes/__init__.py`, `app/core/__init__.py`, `app/repositories/__init__.py`, `app/schemas/__init__.py`, `app/services/__init__.py`, `data/.gitkeep`, `tests/.gitkeep`, `README.md`, and `docs/TESTING.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Create the authorized initial Python package skeleton, dependency pins, ignore rules, CI configuration, and setup instructions.
- Influence: Codex created the scaffold and configuration and updated setup documentation. All eight Python files were empty; no feature implementation, representative data, or tests were generated. CI installed dependencies and compiled the scaffold only.
- Validation: PR #1 reports successful creation of two Python 3.12.13 environments, dependency installation (including an independent `python -m pip install -r requirements.txt`), `python -m pip check` with no broken requirements, `python -m compileall app`, imports of all four dependencies, `git diff --cached --check`, tracked-file/diff inspection, and ignore-rule checks. These are historical reported results, not checks rerun for issue #9. pytest, application startup, and endpoint checks were not performed because no application or tests existed. The implementation diff was inspected for this entry.
- PR or commit: [PR #1](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/1), merged; [implementation commit 0e9f6c8](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/0e9f6c893083a1a5a5c8080d675e1a9bf4e4d6c1).
- Student review status: Confirmed by Gwantana Kiboigo on 2026-09-24 through explicit instruction to update his pending provenance review confirmations. PR #1 still has no separate submitted peer review recorded.

### Entry 4: Align provenance workflow with the course guide

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #9 author; Gwantana confirmed responsibility for this provenance-workflow update on 2026-09-24.
- Artifact: `docs/PROVENANCE.md`, `CONTRIBUTING.md`, `AGENTS.md`, `docs/milestones/M0.md`, `.github/PULL_REQUEST_TEMPLATE.md`, the three `.github/ISSUE_TEMPLATE/` files, and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #9 using the downloaded course guide and replace obsolete instructions to defer the provenance record.
- Influence: Codex extracted the guide's text, drafted the shared record and historical entries, and updated workflow instructions and links. Historical statements are limited to available disclosures, commit history, and PR evidence; no student approval is invented.
- Validation: Compared the required labels and fields with the downloaded guide and inspected documentation history and PR #1. A local Python documentation check passed for all 10 Markdown files (relative links/anchors, fences, whitespace, and obsolete wording), all three issue templates, and all four entries' required fields and labels. `git diff --check` passed. The complete changed documentation was inspected. No application tests are applicable to this documentation-only change.
- PR or commit: [Issue #9](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/9); [implementation commit `1ff670b`](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/1ff670b33599cc92cde73b05bb3b30751277b5a1), which added the shared provenance workflow to `main`.
- Student review status: Confirmed by Gwantana Kiboigo on 2026-09-24 through explicit instruction to update his pending provenance review confirmations. No separate peer review of this historical documentation change is asserted.

### Entry 5: Restaurant schema, sample data, and configuration

- Student(s): Thomas Chen (`Tc2006415`), contributor and issue #3 assignee; Gwantana Kiboigo reports that Thomas confirmed review and responsibility for the generated work on 2026-09-24.
- Artifact: `app/schemas/restaurant.py`, `app/core/config.py`, `data/restaurants.json`, `tests/test_restaurant_foundation.py`, and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Establish the M0 restaurant response contract, representative JSON data, and configurable data location for issue #3.
- Influence: Codex drafted the Pydantic model, sample records, path-selection function, tests, and related README updates from the course requirements and issue acceptance criteria.
- Validation: On Python 3.12, all five foundation tests were observed failing before implementation because the model/configuration modules were missing; after implementation, `python -m pytest tests/test_restaurant_foundation.py -q` and `python -m pytest -q` each passed 5 tests, and `python -m compileall app` passed. PR #11 was peer-reviewed and approved by Gwantana Kiboigo on 2026-09-24. Gwantana Kiboigo also reports that Thomas Chen confirmed he reviewed this generated work on 2026-09-24.
- PR or commit: [Issue #3](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/3); [implementation commit a333af4](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/a333af41265be2cafcb5b054299932239b76a238). [PR #11](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/11).
- Student review status: Confirmed. Peer review is recorded from Gwantana Kiboigo on PR #11, and Gwantana reports that Thomas Chen (`Tc2006415`) confirmed his own review on 2026-09-24.

### Entry 6: Restaurant repository layer

- Student(s): Thomas Chen (`Tc2006415`), recorded implementation-commit and PR author; Gwantana Kiboigo reports that Thomas confirmed review and responsibility for the generated work on 2026-09-24.
- Artifact: `app/repositories/restaurant.py`, `tests/test_restaurant_repository.py`, `README.md`, and `docs/TESTING.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #4's persistence-access layer using the issue #3 restaurant model and configurable data path.
- Influence: Codex drafted the JSON-reading repository, typed results, clean persistence/validation errors, isolated-data tests, and documentation updates.
- Validation: On Python 3.12, all five repository tests were observed failing before implementation because the repository module was missing; after implementation, `python -m pytest tests/test_restaurant_repository.py -q` passed 5 tests, `python -m pytest -q` passed 10 tests, and `python -m compileall app` passed. PR #12 was peer-reviewed and approved by Gwantana Kiboigo on 2026-09-24. Gwantana Kiboigo also reports that Thomas Chen confirmed he reviewed this generated work on 2026-09-24.
- PR or commit: [Issue #4](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/4); [implementation commit 91198fa](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/91198faeb1424f6c4c5dc516de100f7e9221392b); [PR #12](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/12).
- Student review status: Confirmed. Peer review is recorded from Gwantana Kiboigo on PR #12, and Gwantana reports that Thomas Chen (`Tc2006415`) confirmed his own review on 2026-09-24.

### Entry 7: FastAPI application entry point and health endpoint

- Student(s): Sreeram Nara (`SreeramNara`), System Administrator and issue #2 owner.
- Artifact: `app/main.py`, `app/api/routes/health.py`, `tests/test_health.py`, `requirements.txt` (added `httpx2`), and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement issue #2: a runnable FastAPI app exposing `GET /health` and `/docs`.
- Influence: Claude wrote the tests first, then the application entry point, health router, README run instructions, and identified that the pinned FastAPI/Starlette `TestClient` requires the `httpx2` package, which was missing from `requirements.txt`.
- Validation: On Python 3.12.3, `tests/test_health.py` first failed at collection because `httpx2` was missing, then failed 4/4 with `ImportError` because `app.main` had no application. After implementation, `python -m pytest -q` passed 9 tests (14 after rebasing onto `main` with the issue #4 repository tests). `python -m uvicorn app.main:app` was started and `GET /health` returned `{"status":"ok"}` (HTTP 200) and `GET /docs` returned HTTP 200. `git diff --check` passed.
- PR or commit: [Issue #2](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/2); [PR #13](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/13).
- Student review status: Reviewed by Sreeram Nara on 2026-09-24, who ran the test suite and the application locally on Windows with Python 3.12. Peer review is recorded on the PR.

### Entry 8: Test isolation fixtures and pytest in CI

- Student(s): Sreeram Nara (`SreeramNara`), System Administrator and issue #6 owner.
- Artifact: `tests/conftest.py`, `tests/test_test_isolation.py`, `.github/workflows/ci.yml`, `docs/TESTING.md`, and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement the test-infrastructure and CI parts of issue #6.
- Influence: Claude wrote isolation tests first, then an autouse fixture giving every test a temporary copy of the restaurant data, a session check that fails if committed `data/` files change, a CI pytest step with a `git diff --exit-code -- data/` check, and matching documentation.
- Validation: The three isolation tests first errored because the fixture did not exist; after implementation `python -m pytest -q` passed 12 tests (17 after rebasing onto `main` with the issue #4 repository tests). A temporary test that wrote to `data/restaurants.json` made the session check fail as intended (the file was then restored and the test deleted). A fresh Python 3.12 environment installed `requirements.txt` and ran compileall, pytest, and the `data/` diff check successfully. The workflow was not run on GitHub Actions from this environment.
- PR or commit: [Issue #6](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/6); [PR #14](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/14).
- Student review status: Reviewed by Sreeram Nara on 2026-09-24, who ran the test suite and the application locally on Windows with Python 3.12. Peer review is recorded on the PR.

### Entry 9: M0 README

- Student(s): Sreeram Nara (`SreeramNara`), System Administrator and issue #7 owner.
- Artifact: `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement the README part of issue #7 so it covers every M0 documentation item.
- Influence: Claude restructured the README: team name, Python version, setup, virtual environments, dependencies, start command, endpoints, `/docs`, data location, test command, and repository structure.
- Validation: README install and test commands were followed in a fresh Python 3.12 environment on Linux; pytest passed 17 tests, the app served `/health` and `/docs` with HTTP 200, and committed `data/` was unchanged. Windows activation commands were not executed. Relative links were checked to exist. The restaurant endpoint is intentionally not listed until issue #5 merges.
- PR or commit: [Issue #7](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/7); [PR #15](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/15).
- Student review status: Reviewed by Sreeram Nara on 2026-09-24, who ran the test suite and the application locally on Windows with Python 3.12. Peer review is recorded on the PR.

### Entry 10: Team agreement Markdown conversion

- Student(s): Gwantana Kiboigo, Sreeram Nara, and Thomas Chen wrote and signed the agreement on 15/9/2026; Sreeram Nara (`SreeramNara`) added it to the repository for issue #7.
- Artifact: `scrum/team-agreement.md`.
- Label: `AI-REVISED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Convert the team's signed agreement into Markdown at the path M0 requires.
- Influence: Formatting only, plus the explicit "V1" version label and a version-history table that M0 requires. The agreement's wording, decisions, and signatures are the team's and were not changed.
- Validation: The Markdown text was compared against the signed agreement for unchanged wording. `git diff --check` passed.
- PR or commit: [Issue #7](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/7); [PR #15](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/15).
- Student review status: Confirmed by all three team members. Sreeram Nara confirmed the Markdown matches the signed agreement on 2026-09-24; Gwantana Kiboigo confirmed his review and agreement with the Markdown/version-history addition on 2026-09-24; Gwantana also reports that Thomas Chen confirmed his review and agreement on 2026-09-24.

### Entry 11: Restaurant discovery endpoint

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #5 assignee and requester; Gwantana confirmed responsibility for this generated endpoint work on 2026-09-24.
- Artifact: `app/api/routes/restaurants.py`, `app/services/restaurant.py`, `app/main.py`, `tests/test_restaurants.py`, `tests/test_restaurant_service.py`, and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #5 using the merged model, configuration, repository, application, and test-isolation interfaces from issues #2, #3, #4, and #6.
- Influence: Codex wrote tests before implementation, added the service and typed GET route, registered it with FastAPI, and documented the endpoint and request path. No new business rules or persistence schema were introduced. The route maps repository data failures to a generic HTTP 500 response without exposing file paths or validation details.
- Validation: The baseline passed 17 tests. `.venv/Scripts/python.exe -m pytest -q tests/test_restaurants.py tests/test_restaurant_service.py` failed all 10 new tests before implementation because the route/service did not exist. After implementation, `.venv/Scripts/python.exe -m pytest -q` passed all 27 tests; `-m compileall app`, `-m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. A temporary Uvicorn process returned HTTP 200 for `/health`, `/restaurants` (two records), `/docs`, and `/openapi.json`. The initial sandboxed pytest run failed on filesystem permissions; the successful runs used normal filesystem access. One existing Starlette/AnyIO deprecation warning remains.
- PR or commit: [Issue #5](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/5); [PR #16](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/16), branch `feature/5-restaurant-list`.
- Student review status: Confirmed by Gwantana Kiboigo on 2026-09-24 through explicit instruction to update his pending provenance review confirmations. Peer review is also recorded from Sreeram Nara on PR #16 on 2026-09-24.
### Entry 12: M0 provenance review-status audit

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #17 owner.
- Artifact: `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Audit the remaining M0 provenance review-status statements and update them using explicit student confirmation and recorded GitHub review evidence.
- Influence: ChatGPT drafted the review-status edits, converted Gwantana-attributable pending statements to confirmed based on his explicit instruction, and recorded existing peer approvals for PR #11, PR #12, and PR #16. Thomas Chen's self-review was left pending at that time because no confirmation had yet been reported to the assistant; issue #19 later records Gwantana's report that Thomas confirmed his review.
- Validation: The edited statements were checked against issue #17, the existing provenance record, and recorded GitHub reviews. No application code, tests, or runtime behaviour were changed. Unsupported teammate self-review was not inferred.
- PR or commit: [Issue #17](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/17); [status-update commit acbf8d8](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/acbf8d80119fedeb37b8ff1b57ee6450ed5fa382). [PR #18](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/18).
- Student review status: Gwantana Kiboigo explicitly authorized this provenance-status audit and instructed that it be merged without requesting peer review; no separate post-edit peer review is asserted.


### Entry 13: Thomas Chen M0 review confirmation

- Student(s): Gwantana Kiboigo (`gwan-kib`) reporting Thomas Chen's confirmation for the M0 artifacts attributed to `Tc2006415`.
- Artifact: `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Update the M0 provenance record after Gwantana reported that Thomas Chen had confirmed review of his generated M0 work and the Team Agreement Markdown/version-history addition.
- Influence: ChatGPT changed Entries 5, 6, and 10 from pending to confirmed while preserving the source of the confirmation as Gwantana's report, and updated Entry 12 so it no longer implies Thomas's confirmation is unresolved.
- Validation: The edits were limited to provenance documentation. Existing PR #11 and PR #12 peer-review evidence was retained, and the responsible-student confirmation was attributed to Gwantana's report rather than represented as a direct GitHub review from Thomas.
- PR or commit: [Issue #19](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/19). [PR #20](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/20).
- Student review status: Gwantana Kiboigo explicitly supplied the confirmation information used for this update.

### Entry 14: First-time and returning setup documentation

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #21 owner.
- Artifact: `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `README.md`, and `AGENTS.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Add separate setup instructions for a first-time application setup and for quick setup on an already-configured machine, and require future agents to keep those instructions aligned with implementation.
- Influence: ChatGPT drafted both setup guides from the current repository state, replaced duplicated README setup instructions with links to the guides, and added AGENTS.md maintenance rules requiring setup documentation to change alongside setup-relevant implementation changes. The documentation intentionally excludes planned or unimplemented features.
- Validation: The documentation was checked against the current `requirements.txt`, `app/main.py`, health and restaurant routes, restaurant data configuration/repository, pytest isolation fixture, README, and CI workflow. The documented runtime surface is limited to the currently implemented `/health`, `/restaurants`, `/docs`, and `/openapi.json` endpoints. No application code changed. Runtime commands were not executed by ChatGPT; CI and human review remain required before merge.
- PR or commit: [Issue #21](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/21); [PR #22](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/22); branch `chore/21-setup-docs`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections.

### Entry 15: Epic issue template

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #23 owner.
- Artifact: `.github/ISSUE_TEMPLATE/epic.md`, `CONTRIBUTING.md`, and `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Add a reusable epic planning template based on the supplied Milestone 1 specification and the repository's existing issue workflow.
- Influence: ChatGPT drafted the epic template, added contributor guidance describing when to use it, and recorded this provenance entry. The template keeps feature-level acceptance criteria in child user stories rather than duplicating them at epic level.
- Validation: The template was checked against the existing user-story, technical-task, and bug templates and against Milestone 1's requirement that implemented features originate from user stories with acceptance criteria. YAML front matter, Markdown structure, repository paths, and the intended issue-to-epic hierarchy were reviewed. No application code or runtime behaviour changed.
- PR or commit: [Issue #23](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/23); [PR #24](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/24); branch `chore/23-epic-template`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections.

### Entry 16: M0/M1 epic and issue planning

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester of the M1 planning work.
- Artifact: GitHub issues #25–#42, including the retrospective M0 epics, M1 epics, M1 user stories, and M1 technical tasks.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Translate the supplied `Milestone 1 – First Vertical Slice` specification and the repository's completed M0 issue history into a traceable epic → user-story/technical-task plan for M1.
- Influence: ChatGPT created two retrospective M0 epics (#25–#26), three M1 epics (#27–#29), a shared API/data-contract task (#30), the required M1 customer and restaurant-management user stories (#31–#39), and cross-cutting M1 verification/design-decision/submission tasks (#40–#42). The issue bodies include source-grounded scope, acceptance criteria, dependencies, testing expectations, and explicit M1 exclusions. No application code or runtime behaviour was changed.
- Validation: The issue set was checked against the supplied M1 sections for Functional Scope, Required Vertical Slice, Pydantic Models, Persistence, Automated Tests, API Documentation, Frontend, GitHub Collaboration Expectations, Canvas Submission, and Live Demonstration. Existing M0 issues #2–#8 and the current repository tree were inspected so already-implemented M0 work was grouped retrospectively rather than recreated. M1-excluded authentication/authorization, carts, checkout, orders, and deliveries were kept out of implementation scope.
- PR or commit: [M0 Platform epic #25](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/25), [M0 Restaurant epic #26](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/26), [M1 Discovery epic #27](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/27), [M1 Management epic #28](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/28), [M1 Quality epic #29](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/29), and child issues #30–#42; [PR #43](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/43).
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections.

### Entry 17: Structured issue metadata workflow

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #44 owner.
- Artifact: `.github/ISSUE_TEMPLATE/epic.md`, `.github/ISSUE_TEMPLATE/user-story.md`, `.github/ISSUE_TEMPLATE/technical-task.md`, `.github/ISSUE_TEMPLATE/bug.md`, `CONTRIBUTING.md`, `AGENTS.md`, and `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Implement the team's agreed convention for shorter issue titles and structured GitHub/Project metadata before migrating the existing issues.
- Influence: ChatGPT updated all issue templates to separate title text from Type, Role, Workstream, Assignee, Milestone, Parent epic, and Status metadata; changed the epic title prefix to `EPIC: `; made GitHub Relationships the canonical epic hierarchy; documented technical-label usage; and updated contributor/agent guidance to prevent future bracket-prefixed titles.
- Validation: The four issue templates, `CONTRIBUTING.md`, and `AGENTS.md` were checked for consistent terminology and for the distinction between Role and Assignee. The change is documentation/planning configuration only; no application code, tests, API behaviour, or persistence changed.
- PR or commit: [Issue #44](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/44); [PR #45](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/45); branch `chore/44-issue-metadata-docs`.
- Student review status: Gwantana Kiboigo explicitly instructed implementation and merge without waiting for peer review. No separate post-change peer review is asserted.

### Entry 18: Open issue metadata migration

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #46 owner.
- Artifact: GitHub issues #27–#42 and issue #46; `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Migrate the currently open M1 epics, user stories, and technical tasks to the structured issue-metadata convention adopted in issue #44.
- Influence: ChatGPT removed role/milestone bracket prefixes from open issue titles, retained `EPIC: ` as the only planning prefix, shortened selected technical-task titles, and added consistent Project Metadata sections recording Type, Role, Workstream, Assignee state, M1 delivery target, parent epic, and board-status reference. Existing requirements, acceptance criteria, dependencies, testing expectations, and implementation scope were preserved.
- Validation: All open issues were re-queried after the migration. Issues #27–#29 use `EPIC: `; regular issues #30–#42 and #46 have concise titles without bracket prefixes. Project Metadata sections were fetched and checked for the expected Type, Role, Workstream, unassigned state, M1 target, and parent-epic mapping. No assignee, label, implementation behaviour, API contract, test, or persistence change was invented.
- PR or commit: [Issue #46](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/46); [PR #47](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/47); branch `docs/46-issue-metadata-migration`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections.

### Entry 19: M1 restaurant and menu contract

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #30 assignee.
- Artifact: `docs/M1_API_CONTRACT.md`, `docs/milestones/M1.md`, `README.md`, `CONTRIBUTING.md`, and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Prepare the shared M1 API/data contract before the dependent restaurant and menu stories are implemented.
- Influence: Codex drafted the endpoint inventory, request/read/update model responsibilities, cuisine filter, partial-update semantics, identifier ownership, menu containment, JSON persistence compatibility, errors, examples, and child-story verification mapping. Codex summarized the user-supplied M1 specification and recorded that its required search/filter operation supersedes the earlier brief's optional-filtering wording. Engineering choices are explicitly proposed for team review; no feature code, models, tests, or persisted data were changed.
- Validation: Compared the contract with issue #30, child stories #31–#39, the supplied M1 source, and the existing restaurant route/service/repository/schema/configuration/data. A Python documentation check validated 31 relative links, four fenced JSON examples, all eight operation rows, and seven backend child-story mappings. `git diff --check` and `git diff --exit-code -- app tests data requirements.txt` passed. Application tests and test-first failing/passing evidence are not applicable to this documentation-only change. Both setup guides were inspected; current setup behavior remains unchanged. Board status was unavailable because the token lacks `read:project`.
- PR or commit: [Issue #30](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/30); [PR #48](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/48); branch `chore/30-restaurant-menu-contract`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections. The user clarified on 2026-10-04 that PR #48's 2026-10-02 merge recorded team adoption.


### Entry 20: M1 contract review revisions

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #30 assignee; the supplied review does not identify its author.
- Artifact: `docs/M1_API_CONTRACT.md` and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Resolve the three ambiguities supplied in review before team adoption.
- Influence: Codex assigned the shared persistence foundation to #35 before #33/#36 merge, specified a module-level lock covering complete mutations across per-request repository instances, and removed unsupported GET 422 responses. Added future preservation/concurrency checks and explicit adoption evidence requirements.
- Validation: Inspected the current per-request dependency and complete documentation diff. Relative-link and JSON-example checks, `git diff --check`, and `git diff --exit-code -- app tests data requirements.txt` passed. No application behavior or setup changed; application tests are not applicable locally to this documentation-only revision.
- PR or commit: [PR #48](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/48), issue #30, branch `chore/30-restaurant-menu-contract`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections. Review feedback was supplied on 2026-10-02; the user clarified on 2026-10-04 that merging PR #48 recorded adoption of the revised contract.

### Entry 21: Create restaurant and shared persistence foundation

- Student(s): `Tc2006415`, verified issue #35 assignee and PR #51 author.
- Artifact: `app/schemas/restaurant.py`, `app/repositories/restaurant.py`, `app/services/restaurant.py`, `app/api/routes/restaurants.py`, `tests/test_restaurant_create.py`, `tests/test_restaurants.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, and `docs/milestones/M1.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #35's create-restaurant vertical slice and the shared complete-record persistence foundation described in the M1 contract adopted through PR #48.
- Influence: Codex created the request, menu-item, stored-record, and error models; added full-record validation, a process-wide mutation lock and atomic file replacement; added server-generated IDs and the create route; and wrote isolated behavior, failure, concurrency, and OpenAPI tests plus README updates. After PR #51 review, Codex changed the mutation boundary to return the final validated records and made the create response derive from that saved result. The user subsequently clarified that PR #48's merge recorded team adoption; Entry 22 records the status correction.
- Validation: The new tests were run before implementation and failed for the missing POST operation and repository/model methods. A legacy-field regression test then failed with HTTP 500 before the compatibility fix and passed afterward. Using this worktree's Python 3.12 virtual environment, `python -m pytest tests/test_restaurant_create.py -q` passed 24 tests before that added regression, and `python -m pytest -q` passed 51 tests after it. A new review regression test failed with `TypeError` because `mutate_records()` returned the callback's `None`; after the change, `python -B -m pytest -p no:cacheprovider -q tests/test_restaurant_create.py` passed 26 tests and `python -B -m pytest -p no:cacheprovider -q` passed 52 tests. `python -m compileall -q app`, `python -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. A separate Codex review found the legacy-field regression and a concurrency-test timing weakness; both were addressed. GitHub review by `gwan-kib` requested changes; no approval or responsible-student validation is inferred.
- PR or commit: [PR #51](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/51); branch `feature/35-create-restaurant`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Peer review: `gwan-kib` requested changes, approved the corrected PR #51, and it merged on 2026-10-05 (America/Vancouver).

### Entry 22: M1 contract status follow-up and correction

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #30 owner; Thomas Chen (`Tc2006415`), author of associated PR #51. Their issue/PR roles do not by themselves establish authorship of every part of this follow-up.
- Artifact: [Issue #30](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/30), PR #51 description, `docs/M1_API_CONTRACT.md`, `docs/milestones/M1.md`, `README.md`, `CONTRIBUTING.md`, and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address PR #51's contract-status review comment and correct Codex's mistaken interpretation that adoption was still pending.
- Influence: Codex initially reopened #30 because the documentation still said adoption was pending. The user then clarified that PR #48's merge meant the team agreed to the contract. Codex corrected the contract, README, CONTRIBUTING, M1 checkpoint, provenance statuses, and PR #51 description to record adoption at merge revision d4850b8; corrected the issue-body follow-up; and restored #30 to closed. The separate persistence correction in PR #51 is unchanged.
- Validation: The GitHub API verified PR #48 merged on 2026-10-02 at d4850b8. Adoption is recorded from the user's explicit clarification on 2026-10-04. Documentation diff and relative-link checks passed; application code, tests, and data were unchanged in this correction, so application tests were not rerun. Individual student understanding remains unverified.
- PR or commit: [PR #51](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/51); [issue #30](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/30).
- Student review status: Gwantana Kiboigo reported on 2026-10-13 that each team member reviewed their own sections, including the contract/status and associated implementation work. This records review of each student's own contract/status or associated implementation contributions; PR authorship and issue ownership are retained separately.

### Entry 23: Restaurant menu browsing

- Student(s): Sreeram Nara (`SreeramNara`), issue #33 assignee.
- Artifact: `app/schemas/restaurant.py` (`Menu`), `app/repositories/restaurant.py` (`get_record`), `app/services/restaurant.py` (`get_menu`, `RestaurantNotFoundError`), `app/api/routes/restaurants.py`, `app/api/openapi.py`, `app/main.py`, `data/restaurants.json`, `tests/test_restaurant_menu.py`, `tests/test_openapi.py`, `tests/test_restaurants.py`, `tests/test_restaurant_repository.py`, `tests/test_restaurant_create.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, and `docs/QUICK_SETUP.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement issue #33 against the adopted M1 contract so a customer can retrieve a restaurant's menu and items through Route → Service → Repository → JSON, building on the #35 persistence foundation.
- Influence: Claude wrote the tests first, then added the `Menu` read projection, `RestaurantRepository.get_record`, `RestaurantService.get_menu` with `RestaurantNotFoundError`, and the documented `GET /restaurants/{restaurant_id}/menu` route (404 `Restaurant not found`, generic 500). A small OpenAPI post-processing step removes FastAPI's automatic 422 from the menu operation, as the contract requires. After Gwantana's review on PR #52 pointed out that the first version removed 422 from every path-only GET (which would hide a real 422 from a future validated path parameter), Claude restricted it to an explicit list of contract-defined operations and added a regression test with a validated `int` path parameter. Claude added two representative menu items to each committed restaurant record. Two existing tests that implicitly assumed menu-less committed data were changed to state their intent explicitly: the M0 repository test now compares the four-field projection, and the #35 legacy-record test now writes its own record without `menu_items`. README and both setup guides were updated.
- Validation: On Python 3.12.3, the baseline on `main` passed 52 tests. The new test modules then failed at collection because `Menu` and `app.api.openapi` did not exist; after implementing the code, 72 passed and the 2 representative-data tests failed until menu data was added. After the data change, the 2 data-dependent existing tests failed as described and were updated. `python -m pytest -q` then passed 74 tests; `python -m compileall app` and `git diff --check` passed, and the session guard confirmed no test modified committed `data/`. A running Uvicorn server returned 200 with Harbour Slice's two items for `/restaurants/restaurant-002/menu`, 404 for an unknown restaurant, 200 for `/docs`, and OpenAPI listed exactly 200/404/500 for the menu operation while `POST /restaurants` kept its 422. For the review fix, the rewritten helper tests failed first because the explicit operation list did not exist; running the regression scenario against the original helper showed a real 422 from `/things/abc` that the original helper omitted from OpenAPI. After the fix, `python -m pytest -q` passed 75 tests, `python -m compileall app` and `git diff --check` passed, and live OpenAPI still listed 200/404/500 for the menu operation.
- PR or commit: [Issue #33](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/33); [PR #52](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/52); branch `feature/33-menu-browsing`.
- Student review status: Reviewed by Sreeram Nara on 2026-10-05, who confirmed he read the route, service, repository, `Menu` model, OpenAPI helper, and tests, can explain them, and ran the endpoints locally on Windows with Python 3.12. Peer review: Gwantana Kiboigo requested changes on PR #52 (OpenAPI helper scope, this entry); both were addressed.

### Entry 24: Add menu item

- Student(s): `Tc2006415`, verified issue #37 assignee.
- Artifact: `app/schemas/restaurant.py`, `app/services/restaurant.py`, `app/api/routes/restaurants.py`, `tests/test_menu_item_create.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `docs/M1_API_CONTRACT.md`, and `docs/milestones/M1.md`.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #37 against the adopted #30 contract after verifying that #35's persistence foundation and #33's menu browsing were merged into `main` at base `b39f71a62d5279b27aee0817665603fe776b74ac`.
- Influence: Codex added the strict `MenuItemCreate` model, reused its validators for `MenuItem`, implemented parent-scoped item creation inside the existing repository mutation lock, and added the documented POST route. It wrote isolated API/service tests for validation, stable IDs and collision retries, parent scoping, preservation, reload/menu retrieval, failure precedence, failed saves, and OpenAPI. It updated API/setup documentation and corrected stale prerequisite status descriptions; no dependency, storage format, or representative-data change was needed.
- Validation: The Python 3.12 virtual environment was created with `py -3.12 -m venv .venv` and dependencies installed with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Baseline `.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q` passed 75 tests. Before route/service implementation, the new route tests failed 44 cases for the absent endpoint/OpenAPI operation; three service tests then failed for the missing service method. After implementation, the full command passed 122 tests (47 new), including a separate Codex reviewer's independent run. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. An isolated live Uvicorn check using a temporary data copy verified POST 201, subsequent menu GET, unknown-parent 404, invalid-price 422, `/docs`, OpenAPI, and identical menu contents after stopping and restarting the server. The browser's interactive Swagger form was not manually exercised. The Codex code/test review found no actionable defects; this is not student peer approval.
- PR or commit: [Issue #37](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/37); [PR #53](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/53); implementation commit `964e03d`; branch `codex/37-add-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Peer review: `gwan-kib` approved PR #53, which merged on 2026-10-07.

### Entry 25: Safe request-validation responses for issue 37 review

- Student(s): `Tc2006415`, issue #37 assignee.
- Artifact: `app/api/errors.py`, `app/main.py`, `tests/test_validation_errors.py`, `README.md`, `docs/M1_API_CONTRACT.md`, and the issue #37 PR description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Fix the review finding that numeric overflow, raw non-finite values, or escaped unpaired Unicode surrogates turned request-validation failures into HTTP 500 instead of the documented 422. The same defect was reproduced in unmodified `main` through restaurant creation.
- Influence: Codex implemented a shared `RequestValidationError` handler that preserves diagnostic fields, converts non-finite floats to strings, and JSON-escapes Unicode. Request validation and storage behavior remain unchanged. Regression tests cover both POST endpoints, nested invalid inputs, ordinary validation diagnostics, storage isolation, and validation-before-storage precedence.
- Validation: On 2026-10-06, the baseline suite passed 122 tests. Before the fix, `.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q tests/test_validation_errors.py --tb=short` produced 12 failures from HTTP 500 instead of 422 and one passing compatibility case. After the fix, `.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q` passed 135 tests. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, and `git diff --exit-code -- data/` passed. Earlier self-review compared every existing OpenAPI operation/schema with a temporary `origin/main` snapshot and exercised 60 concurrent mixed requests without lost writes; those checks preceded this error-handler fix. See Entry 24 for the item-creation test-first and live-restart evidence. After the fix, a fresh isolated live Uvicorn check confirmed 422 responses for overflow, NaN, and invalid Unicode without storage writes, then successful item creation/menu retrieval and persistence after restart. A final independent Codex review found no actionable defects and reran the full suite successfully (135 passed). Agent checks are not student peer approval.
- PR or commit: [Issue #37](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/37); [PR #53](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/53); implementation commit `964e03d`; branch `codex/37-add-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The original handoff requested preparation for peer review; `gwan-kib` subsequently approved PR #53 and it merged on 2026-10-07.

### Entry 26: Return the created menu item by ID

- Student(s): `Tc2006415`, issue #37 assignee and PR #53 author.
- Artifact: `app/services/restaurant.py`, `tests/test_menu_item_create.py`, and the PR #53 description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address `gwan-kib`'s [PR #53 review comment](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/53#discussion_r4200448710) requesting selection of the created item by its generated ID instead of its list position.
- Influence: Codex captured the final collision-free ID inside the existing locked mutation and selected that ID from the validated saved parent's items. A regression test uses real repository validation and persistence while placing the new item first, covering both immediate ID generation and a collision retry. API, storage format, locking, and normal insertion order are unchanged; neither setup guide needs an update for this internal service change.
- Validation: On 2026-10-07, `.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q tests/test_menu_item_create.py -k saved_order --tb=short` failed both cases before the fix because the service returned the existing item's ID. After the fix, `.\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -q` passed 137 tests. `.\.venv\Scripts\python.exe -m compileall -q app`, `git diff --check`, and `git diff --exit-code -- data/` passed. No live-server check was repeated for this internal selection change; route behavior remains covered by the full suite.
- PR or commit: [PR #53](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/53); branch `codex/37-add-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The reviewer requested the ID-selection change on 2026-10-06, then approved the corrected PR #53 before its 2026-10-07 merge.

### Entry 27: Partial restaurant updates

- Student(s): `Tc2006415`, verified issue #36 assignee.
- Artifact: `app/schemas/restaurant.py`, `app/services/restaurant.py`, `app/api/routes/restaurants.py`, `tests/test_restaurant_update.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `docs/M1_API_CONTRACT.md`, `docs/milestones/M1.md`, and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #36's partial restaurant update using the adopted #30 contract and the merged #35 persistence foundation.
- Influence: Codex added the strict partial-update model, service mutation, PATCH route, isolated tests, and documentation. The service checks existence and updates only explicitly supplied fields inside the existing shared mutation boundary, then projects the validated saved record into its response. IDs, menus, omitted fields, legacy fields, and unrelated restaurants are preserved. No repository, dependency, configuration, or representative-data changes were needed.
- Validation: On 2026-10-06 with Python 3.12.10, `.\.venv\Scripts\python.exe -m pytest -q` passed the 75-test baseline at `b39f71a`. Before implementation, `.\.venv\Scripts\python.exe -m pytest tests/test_restaurant_update.py -q --tb=short` failed all 48 new cases because the PATCH operation and update model were missing. After implementation, that command passed 48 tests and the full suite passed 123 tests. Tests cover partial/multiple/unchanged updates, reloads, menu and legacy preservation, invalid/empty/null/unsupported input, unknown IDs, error precedence, failed atomic replacement and retry, overlapping independent-service updates, and generated OpenAPI. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. A separate read-only Codex review found no actionable issues and independently passed all 123 tests. An inline Python smoke script launched Uvicorn with a temporary data copy, verified PATCH 200/404/422 and `/docs`/OpenAPI, stopped and restarted the server, then verified the updated list and unchanged menu. The interactive Swagger form itself was not manually exercised. A documentation check passed for six files, 24 relative links, and balanced Markdown fences. Both setup guides were updated for the implemented PATCH operation; setup commands were otherwise unchanged.
- PR or commit: [Issue #36](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/36); [PR #54](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/54); branch `codex/36-update-restaurant` based on `b39f71a`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Peer review: `gwan-kib` approved PR #54, which merged on 2026-10-07.

### Entry 28: Restaurant update review and validation-error correction

- Student(s): `Tc2006415`, verified issue #36 assignee.
- Artifact: `app/api/errors.py`, `app/main.py`, `tests/test_validation_errors.py`, `README.md`, and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Review issue #36 against its acceptance criteria and correct a demonstrated failure to return HTTP 422 for invalid request input.
- Influence: Codex traced invalid-input HTTP 500 responses to FastAPI's default validation-error renderer. Rejected JSON numbers such as `1e400` become nonfinite floats, lone surrogates cannot be emitted directly as UTF-8, and rejected raw bytes may not decode as UTF-8. A shared validation-error handler now renders those values safely while retaining the `detail` array, error types, messages, and locations. The existing POST endpoint had the same defect and receives the same fix; request-validation rules, success responses, persistence, and authentication scope are unchanged. The README now lists the error-handling module. Both setup guides were checked and need no further changes because setup/run commands and endpoint contracts are unchanged.
- Validation: `.\.venv\Scripts\python.exe -m pytest tests/test_validation_errors.py -q --tb=short` initially failed all ten JSON-input cases with 500 rather than 422. After correcting serialization, three test assertions were corrected to allow Pydantic's existing union-branch suffix in error locations; no production error paths were removed. Two additional raw-byte cases were then observed failing with 500 before adding safe byte decoding. The final focused run passed all 12 tests; `.\.venv\Scripts\python.exe -m pytest -q` passed 135 tests. All error cases verify unchanged isolated storage. Additional temporary-data probes confirmed rejection of mixed valid/invalid fields, exact ID matching, duplicate restaurant/item IDs, and invalid unrelated menus without writes. A separate Codex review checked the initial shared-handler correction and independently passed the then-current 133-test suite; it requested recording the correction here. That review preceded the additional two raw-byte tests and safe byte decoding.
- PR or commit: [Issue #36](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/36); [PR #54](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/54); branch `codex/36-update-restaurant`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Agent self-review did not replace peer review; `gwan-kib` subsequently approved PR #54 before its 2026-10-07 merge.

### Entry 29: Reconcile PR 54 with merged menu-item creation

- Student(s): `Tc2006415`, issue #36 assignee and PR #54 author.
- Artifact: Restaurant route/schema/service, shared validation-error handler and tests, README, both setup guides, M1 API contract/checkpoint, this record, and PR #54 description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Resolve PR #54's merge conflicts after PR #53 merged into `main` at `e26e29e`.
- Influence: Codex merged `origin/main` into `codex/36-update-restaurant`, preserving restaurant PATCH and menu-item POST, including PR #53's saved-item lookup by ID. It retained main's shared handler name and registration while preserving PR #54's safe byte decoding, combined both validation-test suites without removing cases, and reconciled documentation for both operations. Main's provenance entries 24–26 remain intact; the two issue #36 entries were renumbered 27–28. No API contract, persistence format, dependency, configuration, or committed-data changes were introduced by the resolution.
- Validation: On 2026-10-07, `.\.venv\Scripts\python.exe -m pytest -q` passed 135 tests before merging and 197 after conflict resolution. `.\.venv\Scripts\python.exe -m compileall -q app` and `.\.venv\Scripts\python.exe -m pip check` passed. Both existing test suites were retained for this behaviour-preserving integration; no new feature or new red-green cycle was required. The complete integration diff and both setup guides were reviewed. Live-server checks were not repeated; the combined operations, error cases, persistence, and OpenAPI are covered by the suite.
- PR or commit: [PR #54](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/54); merged base `e26e29e`; branch `codex/36-update-restaurant`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The conflict-resolution checks were agent verification; PR #54 subsequently received `gwan-kib`'s approval and merged on 2026-10-07.

### Entry 30: Partial menu-item updates

- Student(s): `Tc2006415`, confirmed by the user on 2026-10-12 as the responsible student for issue #38.
- Artifact: `app/schemas/restaurant.py`, `app/services/restaurant.py`, `app/api/routes/restaurants.py`, `tests/test_menu_item_update.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `docs/M1_API_CONTRACT.md`, `docs/milestones/M1.md`, this entry, and the issue #38 PR description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #38 using the adopted #30 partial-update contract and review compatibility with the merged restaurant/menu implementations before requesting student review.
- Influence: Codex added `MenuItemUpdate`, a scoped service update inside the existing repository mutation lock, and the PATCH route. The shared `WritePrice` type retains the existing decimal-string validation/normalization for creation and applies it to updates. Only supplied fields change; the response selects the item by parent and item IDs from validated saved records. Tests cover partial/multiple/unchanged updates, strict invalid input, missing/wrong-parent items, empty/legacy menus, corruption, error precedence, failed saves and retry, OpenAPI, and overlapping item updates with item additions and restaurant edits. Both setup guides and implementation-status documentation were updated. No persistence format, repository implementation, dependency, configuration, or representative-data changes were needed.
- Validation: On 2026-10-12 with Python 3.12.10, `.\.venv\Scripts\python.exe -m pytest` passed the 197-test baseline at refreshed `origin/main` (`701e94f`). Before implementation, `.\.venv\Scripts\python.exe -m pytest tests/test_menu_item_update.py -q --tb=short` failed all 72 new cases because the route/model was missing; afterward the same command passed all 72. `.\.venv\Scripts\python.exe -m pytest -q` passed 269 tests. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. An inline Python compatibility check compared generated OpenAPI with a temporary `origin/main` snapshot: all five existing paths and nine existing schemas were unchanged. An isolated live Uvicorn smoke script verified restaurant/item creation, item PATCH 200/404/422, restaurant edits preserving the updated item, `/docs`, `/openapi.json`, and saved values after stopping/restarting the server; original records were preserved. The interactive Swagger form itself was not manually exercised. Codex self-review and an independent read-only Codex review found no actionable defects; the independent reviewer also passed all 269 tests. Setup/run configuration was inspected and unchanged; the new endpoint example was exercised by the live smoke script. Agent checks do not establish student understanding or peer approval.
- PR or commit: [Issue #38](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/38); [PR #55](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55); implementation commit `2089dbb`; branch `codex/38-update-menu-item`, based on `701e94f`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Peer review: `gwan-kib` approved the final PR #55 revision and it merged on 2026-10-12.

### Entry 31: Address menu-item update review feedback

- Student(s): `Tc2006415`, confirmed responsible student for issue #38.
- Artifact: `tests/test_menu_item_service.py`, `tests/test_menu_item_update.py`, `docs/M1_API_CONTRACT.md`, this entry, and the PR #55 description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address `gwan-kib`'s [PR #55 review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55#pullrequestreview-5495961765), followed by a changes-requested review, without silently tightening the adopted price contract.
- Influence: Codex added seven focused service unit cases using a controlled mock repository that executes the real service callback against in-memory models. These check supplied-field-only changes, parent/item scoping, missing-resource errors, preserved unrelated state, and propagation of repository failures. The existing OpenAPI assertion now requires the agreed responses as a subset while retaining response-model checks. The API contract explicitly records full-dataset write cost and process-wide write serialization. The user selected a separately documented price-bound follow-up on 2026-10-12; its record covers team choice, input length/leading zeros, create/update consistency, stored-data compatibility, and future boundary tests. Production behavior and the accepted price syntax remain unchanged. Both setup guides were inspected; no further changes were needed because commands, configuration, and endpoint behavior are unchanged.
- Validation: `.\.venv\Scripts\python.exe -m pytest -q` passed the 269-test baseline, then 276 tests after these changes. `.\.venv\Scripts\python.exe -m pytest tests/test_menu_item_service.py tests/test_menu_item_update.py -q` passed 79 tests. `.\.venv\Scripts\python.exe -m compileall -q app`, `git diff --check`, and `git diff --exit-code -- data/` passed. The added tests characterize existing service behavior; they passed without production edits, so no artificial failing-before cycle was introduced. The complete follow-up diff, including the new test file, was self-reviewed. Live server checks were not repeated for this tests/documentation-only change; earlier runtime evidence is in Entry 30.
- PR or commit: [PR #55](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55); branch `codex/38-update-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. `gwan-kib` requested changes on 2026-10-12; revised PR #55 subsequently received approval and merged that day.

### Entry 32: Enforce the agreed maximum menu-item price

- Student(s): `Tc2006415`, confirmed responsible student for issue #38.
- Artifact: `app/schemas/restaurant.py`, `app/api/routes/restaurants.py`, `tests/test_menu_price_limit.py`, `README.md`, both setup guides, `docs/M1_API_CONTRACT.md`, this entry, and PR #55 updates.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement the user's confirmed maximum price of 999, including the explicit direction to apply it to both new inputs and stored prices, and prepare PR #55 for re-review.
- Influence: Codex added an inclusive `Decimal("999.00")` check to the shared price validator used by create/update requests and persisted menu items. The value is checked before two-decimal formatting. Request violations return 422; invalid stored prices follow the existing repository-data-error path to generic 500 responses without rewriting the file. The user chose strict stored-data validation rather than grandfathering older prices. The contract replaces the earlier deferral with this decision and explicitly records that no separate input-length limit is introduced. OpenAPI descriptions, README, and both setup guides explain the limit and stored-data behavior. The committed sample values were checked (12.50, 14.00, 15.00, 13.50), so no sample-data migration was needed.
- Validation: Before implementation, `.\.venv\Scripts\python.exe -m pytest tests/test_menu_price_limit.py -q --tb=short` produced 25 failures and 12 passing compatibility cases: above-limit values were accepted, stored invalid prices were not rejected, and limit documentation was absent. After implementation, `.\.venv\Scripts\python.exe -m pytest tests/test_menu_price_limit.py -q` passed all 37 cases, and `.\.venv\Scripts\python.exe -m pytest -q` passed 313 tests. Tests cover inclusive bounds, normalization/leading zeros, the first invalid cent, very large values, rejection without writes, pre-save revalidation, generic failures across all six data operations, validation-before-storage precedence, and request/read OpenAPI models. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. Runtime verification used isolated TestClient/repository tests; live Uvicorn checks were not repeated for this shared-validator change. The complete change was self-reviewed before pushing.
- PR or commit: [PR #55](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55); branch `codex/38-update-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The requested re-review was completed: `gwan-kib` approved final revision `296af04` of PR #55 before its 2026-10-12 merge.

### Entry 33: Restaurant details endpoint

- Student(s): Sreeram Nara (`SreeramNara`), issue #31 assignee.
- Artifact: `app/services/restaurant.py` (`get_restaurant`), `app/api/routes/restaurants.py` (`GET /restaurants/{restaurant_id}`), `app/api/openapi.py` (contract operation list), `tests/test_restaurant_details.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, and `docs/QUICK_SETUP.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement issue #31 against the adopted M1 contract so a customer can retrieve one restaurant by its stable ID through Route → Service → Repository → JSON.
- Influence: Claude wrote the tests first, then added `RestaurantService.get_restaurant`, which reuses the existing `RestaurantRepository.get_record` and projects the stored record to the four-field `Restaurant` model, and the documented `GET /restaurants/{restaurant_id}` route (404 `Restaurant not found`, generic 500 with `ErrorResponse`). The operation was added to `CONTRACT_NO_VALIDATION_ERROR_OPERATIONS`, as the contract defines no 422 for it; `PATCH` on the same path keeps its 422. README and both setup guides were updated. An earlier unmerged #31 branch from 2026-10-02 was superseded by this rebuild on the current `main`.
- Validation: On Python 3.12.3 the baseline on `main` passed 197 tests. The new tests then failed (13 failed, 1 passed) because `get_restaurant` did not exist and `GET` on that path returned 405 from the existing `PATCH` route. After implementation, `python -m pytest -q` passed 211 tests; `python -m compileall app` and `git diff --check` passed. A running Uvicorn server returned 200 for `/restaurants/restaurant-001` with the four fields, 404 for an unknown ID, and OpenAPI listed 200/404/500 for GET and 200/404/422/500 for PATCH on `/restaurants/{restaurant_id}`.
- PR or commit: [Issue #31](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/31); [PR #56](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/56), merged into `main`; branch `feature/31-restaurant-details`.
- Student review status: Reviewed by Sreeram Nara, who confirmed on 2026-10-12 that he has read these changes and can explain them. Peer review: Thomas Chen (`Tc2006415`) approved PR #56.

### Entry 34: Integrate restaurant details with menu-item updates and price validation

- Student(s): `Tc2006415`, responsible for issue #38.
- Artifact: Integration of `origin/main` into `codex/38-update-menu-item`, README, this record, `tests/test_menu_price_limit.py`, and PR #55 updates.
- Label: `AI-REVISED`.
- AI tool: Codex.
- Purpose: Resolve conflicts with newly merged PR #56 before handing PR #55 back for re-review.
- Influence: Codex merged main at `c3c8b4a`, retaining the restaurant-details route, service, OpenAPI entry, tests, and setup-guide additions. README conflicts were combined to describe both features. Both provenance records were retained; the imported restaurant-details entry was numbered 33 to avoid the concurrent Entry 30 collision, with its original content and student-review statement preserved. The price-limit regression matrix now also covers the restaurant-details GET operation, checking generic 500 and unchanged storage when another restaurant contains an invalid price. No runtime changes beyond combining the existing implementations were required.
- Validation: `.\.venv\Scripts\python.exe -m pytest -q` passed 328 tests after integration (including the imported 14 restaurant-details cases and one additional price-limit compatibility case). `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --cached --check`, and `git diff --exit-code -- data/` passed. The entire integration diff, including the imported test file and both setup guides, was reviewed. The added compatibility case passed against the combined implementations; no artificial failing-before change was introduced for this behavior-preserving merge. Live-server verification was not repeated.
- PR or commit: [PR #55](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55); integrates [PR #56](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/56) at `c3c8b4a` into branch `codex/38-update-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. Integrating main into the feature branch was separate from approval; `gwan-kib` later approved PR #55's final revision before its 2026-10-12 merge.

### Entry 35: Cuisine filter for the restaurant list

- Student(s): Sreeram Nara (`SreeramNara`), issue #32 assignee.
- Artifact: `app/services/restaurant.py` (`list_restaurants(cuisine)`), `app/api/routes/restaurants.py` (`cuisine` query parameter), `tests/test_restaurant_filter.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, and `docs/QUICK_SETUP.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement issue #32 using the cuisine filter already chosen in the adopted M1 contract (`docs/M1_API_CONTRACT.md`, Filtering).
- Influence: Claude wrote the tests first, then added an optional `cuisine` query parameter to `GET /restaurants`. The route rejects empty or whitespace-only values with 422 through request validation, before storage is read. `RestaurantService.list_restaurants` strips the query and compares whole `casefold()`ed values in stored order without changing stored spelling; no match returns `[]`. The unfiltered list, ignored unknown parameters, and the generic 500 for storage failures are unchanged. README and both setup guides were updated.
- Validation: On Python 3.12.3, starting from the #31 branch (211 passing tests), the new tests ran 14 failed and 4 passed; the 4 passing tests characterize existing behaviour that had to stay unchanged. After implementation, `python -m pytest -q` passed 229 tests; `python -m compileall app` and `git diff --check` passed. A running Uvicorn server returned Cedar Bowl for `?cuisine=japanese`, Harbour Slice for `?cuisine=%20ITALIAN%20`, `[]` for `?cuisine=Japan`, and 422 for a whitespace-only value; OpenAPI documented the optional query parameter with 200/422/500.
- PR or commit: [Issue #32](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/32); [PR #57](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/57), approved and merged into `feature/31-restaurant-details`, then brought into `main` by [PR #59](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/59); branch `feature/32-cuisine-filter`.
- Student review status: Reviewed by Sreeram Nara, who confirmed on 2026-10-12 that he has read these changes and can explain them. Peer review: Thomas Chen (`Tc2006415`) approved PR #57; PR #59, which brought it into `main`, was merged by Gwantana Kiboigo without a separate submitted review.

### Entry 36: Resolve cuisine-filter integration conflicts before merging menu-item updates

- Student(s): `Tc2006415`, responsible for issue #38. Peer reviewer: `gwan-kib`.
- Artifact: Integration with `origin/main`, README, `tests/test_menu_price_limit.py`, API contract/checkpoint implementation status, this record, and PR #55 updates.
- Label: `AI-REVISED`.
- AI tool: Codex.
- Purpose: Address the new merge conflicts after PR #59 and prepare the approved PR #55 for integration as requested by the user.
- Influence: Codex merged main at `5a4f14e`, preserving the cuisine-filter route, service, tests, and setup-guide changes alongside menu-item updates and the agreed price limit. README and provenance conflicts were combined; the imported cuisine-filter entry is numbered 35 to avoid the concurrent Entry 31 collision, preserving its content and historical review status. Added one compatibility case confirming a cuisine-filtered read still returns generic 500 without rewriting data when an excluded restaurant contains an above-limit price. Updated implementation-status documentation to reflect the merged discovery features and actual PR #55 peer approval. No new runtime policy or persistence change was introduced during conflict resolution.
- Validation: `.\.venv\Scripts\python.exe -m pytest -q` passed 347 tests after integration, including the 18 imported cuisine-filter cases and one added price-limit compatibility case. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --cached --check`, and `git diff --exit-code -- data/` passed. Both setup guides and the integration diff were reviewed. This preserves existing behavior, so the compatibility case passed without a new failing-before implementation cycle. Live-server checks were not repeated.
- PR or commit: [PR #55](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/55); integrates [PR #59](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/59) at `5a4f14e` into `codex/38-update-menu-item`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The earlier approval at `8206225` was dismissed after a push. After the authorized conflict resolution, `gwan-kib` approved `296af04` and PR #55 merged on 2026-10-12.

### Entry 37: Basic restaurant-discovery frontend

- Student(s): Sreeram Nara (`SreeramNara`), issue #34 assignee.
- Artifact: `frontend/index.html`, `frontend/app.js`, `frontend/styles.css`, `app/main.py` (static mount at `/app` and `/` redirect), `tests/test_frontend.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, and `docs/QUICK_SETUP.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement issue #34: a basic customer frontend that lists restaurants and shows a selected restaurant's details through the REST API. Sreeram chose plain HTML/JS served by FastAPI (no Node or build step) so the app and page start with one command.
- Influence: Claude wrote the serving tests first, then the page and its script. The script fetches `GET /restaurants` (with the #32 cuisine filter), `GET /restaurants/{restaurant_id}` (#31), and `GET /restaurants/{restaurant_id}/menu` (#33); keeps the selection in the URL hash; shows loading, empty, not-found, and server-error states; ignores stale responses; and renders all API text with `textContent` because restaurants can be created through the API. A blank filter shows the full list instead of sending a request the API would reject. `app/main.py` mounts `frontend/` at `/app` using a path resolved from the source file and redirects `/` there, both excluded from OpenAPI. README and both setup guides were updated.
- Validation: On Python 3.12.3, starting from the #32 branch (229 passing tests), the new frontend tests failed at collection because `FRONTEND_DIR` did not exist; after implementation `python -m pytest -q` passed 237 tests and `git diff --check` passed. A scripted real-browser check (Playwright with Chromium, run outside the repository and not added to `requirements.txt`) against a disposable data copy passed 17/17 checks: redirect, list, filter with case/whitespace, no-match message, blank filter, selection and URL hash, details and two-item menu with prices, back button, unknown restaurant message, an API-created restaurant whose name contains HTML rendered as text without executing, empty-menu message, storage-failure message, and no JavaScript errors. Screenshots were reviewed for layout. Committed `data/` was unchanged.
- PR or commit: [Issue #34](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/34); [PR #58](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/58); branch `feature/34-discovery-frontend`. Review fixes are recorded in Entries 38 and 39.
- Student review status: Reviewed by Sreeram Nara, who confirmed on 2026-10-12 that he has read these changes and can explain them. Peer review on PR #58: Thomas Chen (`Tc2006415`) reviewed with four findings (Entry 38) and Gwantana Kiboigo (`gwan-kib`) requested changes (Entry 39), then approved.

### Entry 38: Frontend review fixes and browser regression tests

- Student(s): Sreeram Nara (`SreeramNara`), issue #34 assignee and PR #58 author. Review findings by Thomas Chen (`Tc2006415`) on PR #58.
- Artifact: `frontend/app.js`, `frontend/styles.css`, `tests/browser/conftest.py`, `tests/browser/test_frontend_browser.py`, `requirements-dev.txt`, `.github/workflows/ci.yml`, `README.md`, `docs/TESTING.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, and `docs/PROVENANCE.md` (PR links in what are now Entries 33, 35, and 37).
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Address the four browser-reproduced findings in Thomas's PR #58 review and add the browser-level regression coverage he requested.
- Influence: Claude first wrote Playwright tests reproducing each finding, then fixed them: every selection change, including clearing it, now invalidates in-flight detail requests; malformed percent-encoding in a deep link shows "That restaurant link isn't valid." instead of throwing and emptying the list; clicking the already-selected restaurant reloads it, so a failed load can be retried; and grid columns, panels, and flex children can shrink with long API text wrapped (`minmax(0, …)`, `min-width: 0`, `overflow-wrap: anywhere`). Playwright is a development-only dependency in `requirements-dev.txt`; browser tests skip where it is missing and CI installs Chromium and sets `REQUIRE_BROWSER_TESTS=1` so they cannot be silently skipped there. The tests run the real app on a local port with the existing isolated-data fixture. Setup and testing docs and the PR links in Entries 30–32 were updated.
- Validation: On Python 3.12.3 with Playwright 1.63.0 and Chromium, the new browser tests first ran 1 passed (normal flow) and 4 failed, each matching Thomas's reproduction: details visible after Back, empty list for `#/restaurants/%`, no retry on re-click, and a 1810px document at a 390px viewport. After the fixes, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 242 tests. Without Playwright, `python -m pytest -q` passed 237 with the browser module skipped; with `REQUIRE_BROWSER_TESTS=1` and no Playwright, collection failed as intended. The earlier 17-check browser script still passed, and a 390px screenshot with long restaurant and menu text stayed 390px wide. Committed `data/` was unchanged. The updated GitHub Actions workflow was not run from this environment.
- PR or commit: [PR #58](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/58); branch `feature/34-discovery-frontend`.
- Student review status: Reviewed by Sreeram Nara, who confirmed on 2026-10-12 that he has read these changes and can explain them. Peer review: the fixes answer Thomas Chen's (`Tc2006415`) PR #58 findings; Gwantana Kiboigo (`gwan-kib`) approved PR #58.

### Entry 39: Independent menu loading and bounded browser-test waits

- Student(s): Sreeram Nara (`SreeramNara`), issue #34 assignee and PR #58 author. Review findings by Gwantana Kiboigo (`gwan-kib`) on PR #58.
- Artifact: `frontend/app.js`, `tests/browser/test_frontend_browser.py`, and `README.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Address Gwantana's two PR #58 review findings: restaurant details must not depend on the menu request succeeding, and the browser test that waits for intercepted requests must not be able to hang.
- Influence: Claude first added a browser regression test with a 200 details response and a 500 menu response, then changed `showDetails` to start both requests together but await them separately. Details render as soon as they arrive; the menu then shows its items, an empty-menu message, or "Could not load the menu: …", and clicking the restaurant again retries. A details failure still shows the existing restaurant error. The menu promise has a no-op rejection handler so an ignored menu failure cannot surface as an unhandled rejection. The polling loop was replaced by a `_wait_until` helper with a 5-second limit and a descriptive assertion; the shared 500 response helper replaced a duplicated inline one.
- Validation: On Python 3.12.3 with Playwright 1.63.0 and Chromium, after merging `main` (including #55), the new menu-failure test failed because the details panel was hidden; after the change all 6 browser tests passed. A temporary test (not committed) calling `_wait_until` with a condition that never becomes true failed after 300 ms with "Timed out after 300 ms waiting for a request that is never sent" instead of hanging. With `main` merged, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 361 tests; without Playwright, `python -m pytest -q` passed 355 with the browser module skipped. `python -m compileall app` and `git diff --check` passed, the earlier 17-check browser script still passed, and committed `data/` was unchanged.
- PR or commit: [PR #58](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/58); branch `feature/34-discovery-frontend`.
- Student review status: Reviewed by Sreeram Nara, who confirmed on 2026-10-12 that he has read these changes and can explain them. Peer review: Gwantana Kiboigo (`gwan-kib`) requested these changes on PR #58 and then approved it.

### Entry 40: Create-restaurant management frontend

- Student(s): Thomas Chen (`Tc2006415`), issue #39 assignee.
- Artifact: `frontend/create-restaurant.html`, `frontend/create-restaurant.js`, navigation in `frontend/index.html`, `frontend/styles.css`, `tests/browser/test_create_restaurant_browser.py`, README, both setup guides, testing documentation, M1 checkpoint/API-contract selection notes, and this record.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Implement issue #39 using Create restaurant, explicitly selected by the user on 2026-10-12, on top of the merged PR #58 frontend.
- Influence: Codex recorded the selected operation before implementation, wrote browser tests first, and added a form served by the existing FastAPI static mount. The form submits name, cuisine, and description to the existing `POST /restaurants`, displays API validation/error feedback, preserves input on failure, prevents concurrent submissions, and links a confirmed creation to the customer details page. Lost/unexpected responses advise checking the list before retrying; there is no automatic POST retry. Existing backend rules, persistence, authentication scope, dependencies, and run commands are unchanged. Setup and workflow documentation describe the added page.
- Validation: Python 3.12 virtual environment created with `py -3.12 -m venv .venv`; installed the existing `requirements.txt` and `requirements-dev.txt` and Playwright Chromium. An initial baseline attempt ran before the browser download finished (355 passed, 6 browser setup errors); after installation, `$env:REQUIRE_BROWSER_TESTS = '1'; .\.venv\Scripts\python.exe -m pytest -q --ignore=tests/browser/test_create_restaurant_browser.py` passed all 361 existing tests. The new module failed all 10 cases before implementation because the page/navigation did not exist. Its first implementation run passed 9 cases, with one assertion corrected to include the empty, CSS-hidden error region. The full required-browser suite (`$env:REQUIRE_BROWSER_TESTS = '1'; .\.venv\Scripts\python.exe -m pytest -q`) then passed 371 tests. Browser coverage includes real persisted creation/reload, API 422 correction, storage failure/retry, lost response after a real save without an automatic retry, malformed responses, duplicate-submit protection, safe HTML-like text, and phone/keyboard interaction. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. Agent validation does not certify student understanding; hosted CI has not run for this branch.
- Additional validation: Desktop (1100px) and phone (390px) screenshots of the form, validation errors, and success were generated against disposable storage and visually inspected. An independent Codex reviewer reported no actionable defects and reran all 10 new browser tests successfully. Actual screen-reader announcements were not tested; keyboard interaction and validation associations were checked. This agent review is not student peer approval.
- PR or commit: [Issue #39](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/39); [implementation commit a64684f](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/a64684f); branch `feature/39-create-restaurant-frontend`, based on merged PR #58 at `636275d`. Integration with `main` preserves PR #60's review-status updates alongside this entry.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. The earlier local-use report did not specify test cases. Separately, `gwan-kib` approved corrected PR #61, which merged on 2026-10-12.

### Entry 41: Address create-restaurant peer-review feedback

- Student(s): Thomas Chen (`Tc2006415`), issue #39 assignee. Peer reviewer: Gwantana Kiboigo (`gwan-kib`).
- Artifact: `frontend/create-restaurant.js`, `tests/browser/test_create_restaurant_browser.py`, README, first-time setup, testing documentation, this record, and PR #61 review replies/description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address both changes requested in [the PR #61 review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/61#pullrequestreview-5498289822), as explicitly requested by the user, and request re-review.
- Influence: Codex added a 15-second AbortController timeout covering the POST and response-body read, retained the uncertain-save warning and entered values on cancellation, and cleared the timer/restored controls in `finally` without automatic retry. Input listeners remove a previously rejected field's message and ARIA error attributes once its text is nonblank, retaining other errors and keeping backend validation authoritative. Added browser regressions for a never-responding request and correction before resubmission. Updated behavior/testing documentation; reviewed both setup guides, with no change needed to quick setup because commands, dependencies, and URLs are unchanged.
- Validation: With `$env:REQUIRE_BROWSER_TESTS = '1'`, `.\.venv\Scripts\python.exe -m pytest -q tests/browser/test_create_restaurant_browser.py -k 'corrected_field or stalled_post' --tb=short` failed both new cases before the fixes: a corrected name retained `aria-invalid`, and a stalled request kept controls disabled. After the timeout fix, the focused stalled-request case passed; after the field correction fix, the full management module passed all 12 cases. `.\.venv\Scripts\python.exe -m pytest -q` passed 373 tests with no skips. `.\.venv\Scripts\python.exe -m compileall -q app`, `.\.venv\Scripts\python.exe -m pip check`, `git diff --check`, and `git diff --exit-code -- data/` passed. The stalled-request test advances the browser clock, checks preserved values/no automatic retry, then performs a successful manual submission. The correction case checks each field independently, leaves still-blank fields invalid, and confirms no new write before resubmission. Independent agent review found no actionable defects. Response-body timeout handling was inspected but not separately exercised with a streaming-response test; actual screen-reader announcements were not tested.
- PR or commit: [PR #61](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/61), branch `feature/39-create-restaurant-frontend`.
- Student review status: Reviewed by Thomas Chen (`Tc2006415`), as reported by Gwantana Kiboigo on 2026-10-13. `gwan-kib` requested the two fixes, then approved corrected revision `c3ac7db`; PR #61 merged on 2026-10-12.

### Entry 42: Issue 62 preparation

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #62 author/assignee and requester; the user confirmed on 2026-10-12 that ChatGPT provided guidance and he wrote the final issue text.
- Artifact: [Issue #62](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/62) and its documentation-reconciliation scope.
- Label: `AI-ASSISTED`.
- AI tool: ChatGPT, confirmed by the user. Codex performed the subsequent reconciliation separately in Entry 43.
- Purpose: Prepare the documentation audit/task that prompted this reconciliation.
- Influence: The user confirmed that AI supplied guidance and he wrote the final issue content. ChatGPT's guidance influenced the documentation audit/task scope; it is classified `AI-ASSISTED` because the student authored the final artifact.
- Validation: Codex read the full live issue and compared its scope against repository documents, implementation, merged PRs, and pending release issues. The user's explicit confirmation establishes the AI role and student authorship; no original preparation transcript or separate post-draft peer review was supplied.
- PR or commit: [Issue #62](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/62); recorded in [PR #63](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/63), branch `docs/62-m1-documentation-reconciliation`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections.

### Entry 43: Reconcile M0/M1 repository documentation

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #62 assignee.
- Artifact: `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `docs/milestones/M0.md`, `docs/milestones/M1.md`, `docs/M1_API_CONTRACT.md`, `docs/PROVENANCE.md`, `docs/TESTING.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `scrum/SPRINT-Planning-M1.md`, and issue #62's parent relationship/epic checklist.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Complete issue #62's documentation-only reconciliation using current implementation, merged PR/review/tag evidence, course checkpoints, and the authorized scope.
- Influence: Codex corrected stale drafting and PR-integration claims, preserved milestone requirements and dated provenance chronology, reconciled implementation/sprint progress, updated finalized Role/Quality Control terminology while flagging unavailable live Project fields, reduced README/API duplication, repaired navigation, and supplied a disposable-data procedure. The signed Team Agreement V1 and application/test/config/data files are unchanged. Roster, review gaps, deadline metadata, Decision Receipt, and submission remain explicit human/release follow-ups.
- Validation: A temporary Python validator checked all 17 tracked Markdown files, 74 local links/anchors, four fenced JSON examples, balanced fences, route/command/URL references, both new entries' required fields/labels, and exactly 11 Markdown-only changed files. It verified that the original provenance prefix and all application/test/frontend/config/data files and the signed agreement are unchanged. `git diff --check` passed. With Python 3.12.13, the documented PowerShell disposable-copy commands ran successfully; an isolated Uvicorn `--reload` smoke helper checked 10 GET surfaces (both pages, health/list/filter/details/menu, Swagger/OpenAPI, root redirect) and the contract's OpenAPI response codes. Data stayed unchanged. Helpers were run with `.\.venv\Scripts\python.exe -B` from the repository root and kept in the temporary directory. Dependency installation, new-machine setup, macOS/Linux shell examples, manual POST/PATCH experiments, interactive Swagger/browser workflows, and the pytest/Playwright suite were inspected or left to #40/#42, not executed in this task. Latest integrated-main CI was in progress; historical results remain attributed above.
- PR or commit: [Issue #62](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/62); [PR #63](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/63); [documentation commit afc6c18](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/afc6c18b8962c079897d5a21210bab2d5e98f54b); branch `docs/62-m1-documentation-reconciliation`.
- Student review status: Reviewed by Gwantana Kiboigo (`gwan-kib`), confirmed by his 2026-10-13 report that every team member reviewed their own sections. Formal teammate approval and merge of PR #63 remain separate; issue #62 is not complete until those requirements are met.

- Follow-up (2026-10-13): At the user's request, Codex removed the standalone Status reconciliation section and updated outstanding individual-review statements using Gwantana's explicit report that all members reviewed their own sections. Verified later peer-approval/merge facts are retained in the relevant entries. The temporary review-status validator passed for all 43 entries, preserved their labels/artifacts/purposes/validation/PR references, and confirmed the 23 updated review records and single-file follow-up scope. Markdown verification passed for 17 files, 74 local links/anchors, four JSON examples, and balanced fences; git diff --check passed. No application tests were rerun.

### Entry 44: M1 menu-item price validation Decision Receipt

- Student(s): Gwantana Kiboigo (`gwan-kib`), who requested this documentation; student verification and acceptance are pending.
- Artifact: `docs/DECISION_RECEIPT.md`, supporting README navigation, and `docs/milestones/M1.md` reference.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Document the menu-price representation and validation decision already adopted for M1, in support of issues #41 and #64.
- Influence: ChatGPT drafted the concise receipt, including code-grounded rationale, examples, alternative approaches labeled as comparisons, trade-offs, and links to existing implementation/tests. It also linked the receipt from README and the M1 checkpoint. No application code, tests, API contract, or data were changed.
- Validation: Inspected `app/schemas/restaurant.py`, `tests/test_menu_price_limit.py`, the adopted M1 contract, the price-bound review in PR #55, and issue #41 against the documented behavior. Verified the GitHub compare diff contains four documentation-only files and checked 10 relative links across the changed documents; all links target tracked paths. This is documentation-only work; no application tests have been run as part of this task. Teammate review and ability to explain the receipt remain to be confirmed.
- PR or commit: [Issue #64](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/64); [existing Decision Receipt task #41](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/41); [receipt commit b5c6630](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/b5c66302db7a7e815b180625d482fbca3a2f07cd); [PR #65](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/65); branch `docs/64-menu-price-decision`.
- Student review status: Pending: Gwantana and at least one teammate should read the receipt, check it against the code and agreed price rule, and be able to explain its rationale. No review or approval is claimed.

### Entry 45: Code file purpose descriptions

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #66 assignee; review of this new contribution remains to be confirmed.
- Artifact: Issue #66; purpose comments in 34 Python application/test, frontend, and CI files; `AGENTS.md`; this record; and the task PR.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Explain each meaningful code file's role in Food4Thought and establish the requested convention for new and changed files.
- Influence: Codex prepared the issue, inspected the 37 applicable files, wrote about two sentences for 34 files, and retained adequate existing descriptions in `tests/conftest.py`, `tests/browser/conftest.py`, and `frontend/app.js`. It added agent instructions to include purpose descriptions in new code files and review/update them alongside changes, using valid comments and preserving required leading syntax. Empty package markers, data, dependency manifests, and unrelated documents are unchanged. Entry 45 avoids colliding with the Decision Receipt entry numbered 44 in open PR #65.
- Validation: Baseline `.\.venv\Scripts\python.exe -m pytest -q` and post-change `.\.venv\Scripts\python.exe -m pytest -q -rs` each passed 355 tests with two browser modules skipped because Playwright is not installed, plus one existing Starlette/AnyIO deprecation warning. A temporary Python checker verified all 37 meaningful-code files have descriptions (34 additions, three retained), all 38 tracked Python ASTs are identical to main, and newly commented frontend/workflow contents match main after removing the added headers. It verified the 36-file scope, previous provenance prefix, required entry fields, and nine local Markdown links/anchors. `git diff --check` passed. The initial checker flagged a wrapped hyphenated word in a description; comments were rewrapped without splitting words and the checker then passed. No new behavior or tests were introduced, so a failing-before cycle is not applicable. Setup guides were inspected; prerequisites, commands, data configuration, and URLs are unaffected.
- PR or commit: [Issue #66](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/66); branch `chore/66-file-purpose-descriptions`; [PR #67](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/67); implementation commit `09510fa`.
- Student review status: Pending for this new contribution. The earlier confirmation covers previously reviewed work; it does not establish review of these newly generated descriptions. The user requested that the PR be opened without review requests.

### Entry 46: Decision Receipt cleanup and main integration

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #64 assignee and requester; review of this follow-up remains unconfirmed.
- Artifact: `docs/DECISION_RECEIPT.md`, `docs/PROVENANCE.md` conflict resolution, integration with current main, and PR #65's description.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Remove the receipt's TA explanation and everything beneath it, then resolve PR #65's merge conflicts as requested.
- Influence: Codex removed the complete final TA section, including its concluding paragraph. It integrated main at `ba2dd7d` and resolved the provenance conflict by retaining the Decision Receipt's Entry 44 and main's code-description Entry 45 in order, without changing their recorded content or student review claims. All code descriptions and agent instructions from main are preserved; no application, test, configuration, dependency, data, or adopted price-contract changes are introduced by this PR.
- Validation: Documentation validation passed for 18 Markdown files and 80 local links/anchors, including balanced fences, the exact receipt cutoff, no conflict markers or unmerged index entries, unchanged original provenance entries, and ordered Entries 1–46. git diff --check and git diff --cached --check passed; the net diff against main contains only the four intended documentation files, with no code, test, configuration, dependency, data, or agent-instruction differences. Application tests are not rerun for this documentation-only follow-up; historical checks retain their original attribution.
- PR or commit: [PR #65](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/65); [issue #64](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/64); branch `docs/64-menu-price-decision`; integrates main at `ba2dd7d`.
- Student review status: Pending for this follow-up. Neither the requested edits nor agent checks establish teammate approval, demonstration readiness, or completion of issue #41.

### Entry 47: M1 tests, persistence, errors, and OpenAPI audit

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #40 assignee and requester; student review of this contribution remains unconfirmed.
- Artifact: `docs/M1_QUALITY_AUDIT.md`, `docs/milestones/M1.md`, this record, issue #40 status, and the audit PR.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Perform issue #40's integrated M1 quality audit and record actual verification evidence.
- Influence: Codex inspected the supplied milestone, adopted contract, routes, schemas, service/repository, isolation fixtures, feature/browser tests, and generated OpenAPI. It ran the existing full suite and a temporary contract/workflow checker, generated the audit report, and reconciled milestone status. No application behavior, permanent tests, data, dependencies, setup requirements, or contracts changed; no uncovered feature defect was found.
- Validation: On integrated main `acccb0b`, `.\.venv\Scripts\python.exe -m compileall app` passed; required-browser `.\.venv\Scripts\python.exe -m pytest -q -rs` passed all 373 tests with no skips and one existing Starlette/AnyIO deprecation warning in 16.84s. `git diff --exit-code -- data/` was empty, and session data hashes were unchanged. A temporary checker passed the full eight-operation OpenAPI/model/reference comparison and isolated create/read/filter/update/reload workflow plus representative 422/404/500 responses. Documentation verification passed for 19 Markdown files and 105 local links/anchors, balanced fences, no conflict markers, ordered Entries 1–47, unchanged original entries, and the exact three-document scope. git diff --check passed; application/test/frontend/data/configuration/dependency/setup-guide diffs are empty. Integrated-main CI run 38370585544 attempt 2 passed all checks (373 tests, two browser callback/teardown warnings, 7.46s), as did PR #68's initial CI (373 tests, two warnings, 7.66s). The original main attempt stalled after health tests and was cancelled to inspect logs and rerun the unchanged revision; its cause and the browser warnings remain unresolved and are explicitly recorded.
- PR or commit: [Issue #40](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/40); branch `docs/40-m1-quality-audit`; audited main `acccb0bbecb94ab23b727808d95787daadfc2e82`; [PR #68](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/68); audit commit `711f126`.
- Student review status: Pending for this audit contribution. Agent results establish neither student understanding nor formal peer approval; the separate explicit confirmation for issue #41 does not cover this new report.

### Entry 48: Edit existing restaurant frontend

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and assigned contributor; personal review and ability to explain the new implementation remain unconfirmed.
- Artifact: `frontend/edit-restaurant.html`, `frontend/edit-restaurant.js`, `frontend/index.html`, `frontend/app.js`, `tests/browser/test_edit_restaurant_browser.py`, `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md`, `docs/TESTING.md`, this provenance entry, and PR #70.
- Label: AI-GENERATED.
- AI tool: ChatGPT (GPT-6).
- Purpose: Implement a browser interface to edit restaurant information through the already implemented GET and PATCH API operations without changing backend contracts or stored-data structure.
- Influence: The tool created the issue, tests, edit form, frontend request/response handling, selected-restaurant link, and updated documentation. The editor sends only changed name/cuisine/description fields; restaurant ID and menu are never part of the payload. It handles field validation, missing records, server failures, and uncertain network outcomes without automatic retries. All API and persistence business rules remain server-owned.
- Validation: Test-first PR workflow: `tests/browser/test_edit_restaurant_browser.py` was committed on its own before implementing the page. CI on test-only commit `56912b6` completed with **373 existing tests passed and 10 new tests failed** because the edit page returned 404. The implementation CI run on commit `f3d74f3` passed **383 tests, no skips**, including all ten new edit-restaurant browser tests. The CI job compiled the app and checked that committed `data/` files were unchanged. The later provenance-only commit must also be checked before merge. Tests use the repository's isolated JSON fixtures, not committed data.
- PR or commit: [Issue #69](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/69); branch `feature/69-edit-restaurant-frontend`; [PR #70](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/70).
- Student review status: Pending. Automated checks and this AI-generated entry do not establish peer approval, student understanding, or merge readiness.

### Entry 49: Address edit-restaurant review feedback

- Student(s): Gwantana Kiboigo (`gwan-kib`), PR #70 requester; student review of these fixes and ability to explain the implementation remain unconfirmed.
- Artifact: `frontend/edit-restaurant.js`, `tests/browser/test_edit_restaurant_browser.py`, `docs/TESTING.md`, this record, and [PR #70](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/70).
- Label: AI-GENERATED.
- AI tool: ChatGPT (GPT-6).
- Purpose: Address two inline P2 review findings about browser control newline normalization and the differences between JavaScript and Pydantic Unicode whitespace stripping.
- Influence: The tool added regressions for a multiline restaurant name, CRLF description (including an unchanged form and subsequent partial update), and U+0085 surrounding a name on successful PATCH. It updated the editor to compare against the values the HTML controls actually display, refreshing that baseline after each successful save. It removed the JavaScript `trim()` equivalence check from save-response validation while keeping the 200 status, complete response shape, and requested-ID checks. The API still controls normalization and persisted data. No backend code, schema, or storage format changed.
- Validation: Tests were committed before the behavior fix. The test-only CI run for `813d088` completed with **3 failed, 383 passed**: all three new regressions failed for the reported issues, not for environment failures. The implementation commit is `69b9604`. Full passing verification is pending CI on the final PR head; do not infer success until it is checked. Browser tests use isolated restaurant JSON copies; CI checks that tracked data is unchanged.
- PR or commit: [PR #70](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/70), [Issue #69](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/69); test commit `813d088`, fix commit `69b9604`; branch `feature/69-edit-restaurant-frontend`.
- Student review status: Pending. No student sign-off or peer approval is inferred from automated checks or agent-generated changes.

### Entry 50: Improve code file purpose descriptions

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester; student review of this contribution remains unconfirmed.
- Artifact: Leading purpose descriptions in all 40 meaningful application, frontend, test/fixture, and CI files; this record; and the task PR.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Make each file's responsibility and relationship to Food4Thought's architecture easier to understand during a code walkthrough.
- Influence: Codex revised the opening descriptions to explain layer boundaries, persistence guarantees, frontend request/error handling, test responsibilities, isolation, and required browser coverage. Following the user's clarification, changes are confined to file headers; existing inline comments and function/class docstrings remain unchanged. Duplicate comment/docstring headers in the three browser-test modules were consolidated. PR #70 merged during publication; Codex integrated main `e811ee4`, preserved its complete edit-restaurant implementation and Entries 48/49, resolved the discovery-header/provenance conflicts, and reviewed the three newly merged code files' descriptions. Empty package markers, data, dependencies, setup guides, and agent instructions are unchanged relative to that main. Entry 50 avoids a collision with PR #70's disclosures.
- Validation: On initial base `c0a34f7`, baseline and pre-integration `$env:REQUIRE_BROWSER_TESTS = '1'; .\.venv\Scripts\python.exe -m pytest -q -rs` each passed all 373 tests with no skips and one existing Starlette/AnyIO deprecation warning (13.08s and 14.31s). Initial sandbox runs failed to access pytest temporary/cache directories; the permitted runs passed. After integrating main `e811ee4`, the same required-browser command passed all 386 tests with no skips and the same warning in 15.34s; `.\.venv\Scripts\python.exe -m compileall -q app`, `git diff origin/main --check`, and `git diff origin/main --exit-code -- data/` passed. The temporary checker verified that all 40 files are identical below their leading descriptions relative to the updated main, all 39 tracked Python ASTs match apart from module purpose docstrings, generated OpenAPI exactly matches the pre-edit snapshot, and data/package markers/dependencies/setup guides/agent instructions are unchanged. Historical provenance, including Entries 48/49, was preserved and the complete net diff was reviewed. No behavior or tests changed, so a failing-before cycle is not applicable. Both setup guides were checked for impact and need no changes; no new-machine setup or manual screen-reader check was performed.
- PR or commit: [PR #72](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/72); [header commit b103bf6](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/b103bf6); branch `docs/improve-code-comments`, based on refreshed `origin/main` at `c0a34f7`. No matching open task issue was found. Live Project Board inspection failed because the credential lacks `read:project`; no Board metadata was changed.
- Student review status: Pending for this new contribution. Agent checks do not establish student understanding or teammate approval; no merge is authorized by this task.

### Entry 51: Proposed M2 API and persistence contracts

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue #77 coordinator. Sreeram Nara and Thomas Chen retain their assigned implementation ownership; their review of this proposal has not occurred.
- Artifact: `docs/M2_API_CONTRACT.md`, `docs/DATA_MODEL.md`, `docs/examples/m2.json`, `docs/milestones/M2.md`, `tests/contracts/`, README/testing navigation, this record, and the task PR.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Prepare source-aware M2 interface decisions, concrete examples and reusable isolated test support so the two backend owners and frontend owner can develop independently, without duplicating their application repositories.
- Influence: Codex inspected current main, M1 implementation/contracts/tests/CI, issue #77 and repository conventions. It drafted proposed customer/ownership, cart/money/availability, order/snapshot and checkout failure/retry contracts, including a persisted order receipt keyed by cart ID/revision and a conditional cart reset. It added test-only models, ports, in-memory doubles and disposable-store fixtures; no application code, dependencies, representative data, runtime configuration, M1 contract or setup commands changed. The requester authorized drafting the decisions and opening a PR without requesting reviews. The original full project customer/authentication source was unavailable, so the exact source-required fields and full role/ownership mapping are explicitly unresolved rather than invented. M2 assignment text captured on 2026-10-22 was re-read; the live page could not be reverified because computer use could not determine the browser URL. The proposal does not certify team adoption, implement M2 features, or claim an architectural-improvement credit.
- Validation: Test-first `python -u -m pytest -q tests/contracts --basetemp=../pytest-contract-red` failed as expected with missing `contracts.m2` before that support module was written. After implementation, the focused contract run passed 21 tests. Using the existing project Python 3.12.13 environment with normal local access, baseline required-browser pytest passed 386 tests; final `REQUIRE_BROWSER_TESTS=1` plus `python -u -m pytest -q --basetemp=../pytest-final-full` passed 407 tests with no skips and one existing Starlette/AnyIO deprecation warning in 13.94 seconds. `python -m compileall -q app`, the session guard over all `data/` files, `git diff --exit-code -- data/`, `git diff --check`, and local Markdown link/anchor checks passed. Restricted local test runs stalled on the health request and were stopped; successful runs used normal local access. The doubles validate only handoff support and are not real authorization/checkout/restart/concurrency/integration evidence. Both setup guides were checked for impact and remain unchanged because no operational behavior changed. Published-head CI is recorded separately in the PR.
- PR or commit: [Issue #77](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/77); branch `docs/77-m2-contracts`, based on main `87ce91c1a28648f849063a46620a7321a6d2e637`; the PR links this entry and the outstanding adoption gates.
- Student review status: Pending. No teammate review has been requested, no approval or student understanding is inferred, and #77 remains open pending source reconciliation, recorded teammate agreement, peer-reviewed merge and actual integration evidence.

### Entry 52: M2 contract review follow-up

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and #77 coordinator. Thomas Chen (`Tc2006415`) supplied the review findings.
- Artifact: `docs/M2_API_CONTRACT.md` and `docs/milestones/M2.md`.
- Label: `AI-GENERATED`
- AI tool: Codex.
- Purpose: Address the checkout sequence, adoption checklist and requirements traceability findings in PR #105.
- Influence: Codex documented the customer reload inside the workflow lock, separated the adoption and issue completion checklists, and traced the confirmed requirements to M2 §§3–4 and the repository's summary of backend authority. The exact project fields, authentication mechanism, role permissions and ownership assignment still need the original course brief. Developer agreement remains pending documentation.
- Validation: Checked checkout sequencing and lock scope, separation of the two checklists, the source distinctions, and Markdown links and anchors against the PR tree. Application tests are outside this documentation change's scope. Real checkout concurrency, persistence and restart verification remain integration work.
- PR or commit: [PR #105](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/105) and [Thomas's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/105#pullrequestreview-5791463356).
- Student review status: Pending for this revision.

### Entry 53: M2 authentication and authorization design

- Student(s): Sreeram Nara (`SreeramNara`), issue #78 assignee.
- Artifact: `docs/AUTH_DESIGN.md`; password redaction in `app/api/errors.py` and `tests/test_credential_redaction.py`; `tests/contracts/auth.py`, `tests/contracts/conftest.py` and `tests/contracts/test_auth_fixtures.py`; the store-list check in `tests/contracts/test_m2_contract.py`; `requirements.txt`; and the #78 links in `docs/M2_API_CONTRACT.md`, `docs/DATA_MODEL.md`, `docs/examples/m2.json`, `docs/milestones/M2.md` and `docs/FIRST_TIME_SETUP.md`.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Complete #78: record what the project brief and M2 assignment require for authentication, propose the mechanism, role/ownership/customer-state matrix, identity/authorization boundary, errors and lifecycle, and provide isolated fixtures and a denial-test list for #79–#84 and #94.
- Influence: Claude drafted the design and its decisions: email/password with pwdlib Argon2id hashing, opaque server-side bearer tokens stored as SHA-256 digests with 24-hour expiry, provisioned staff accounts with restaurant ownership, administrators limited to creating restaurants, and authorization in services. Sreeram did not choose between the options offered, so Claude applied its recommended options; they are listed as open questions for team review. Claude found that the shared 422 handler echoed submitted passwords, including valid ones inside missing-field errors, and changed it to redact `password` values. It wrote the fixtures and updated the related documents.
- Validation: A probe app on the pinned FastAPI showed that the old handler returned a rejected password and a valid password, that a dependency 401 precedes body validation, that malformed JSON returns 422 before dependencies run, and that pwdlib produces verifiable Argon2id hashes. The redaction tests failed 3 of 4 against the old handler and passed after the change. The fixture tests first failed collection because the module was missing, then passed; the #77 store-list test was updated for the two new stores. With Python 3.12, `python -m compileall -q app` passed and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 419 tests with the committed-data guard. `git diff --check` and a local Markdown link/anchor check of the changed documents passed; `data/` was unchanged. The Figma mockup could not be opened and remains unverified. No authentication route is implemented yet.
- PR or commit: [PR #106](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/106), commit [`0b01511`](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/0b01511abe7f2f5d943553ca69418b9e25e603a0); branch `docs/78-auth-design`. Review follow-up: Entry 54.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this design and can explain it. This is his own statement, not an agent check. PR #106 was reviewed by teammates and merged on 2026-11-19.

### Entry 54: PR #106 review follow-up for the authentication design

- Student(s): Sreeram Nara (`SreeramNara`), issue #78 assignee and PR #106 author. Review findings by Thomas Chen (`Tc2006415`) and Gwantana Kiboigo (`gwan-kib`) on PR #106. Sreeram created issues #107 and #108, checked the Figma sign-in screen, and reported the team's agreement on the policy choices.
- Artifact: `app/api/errors.py`; `tests/test_credential_redaction.py`; `tests/conftest.py` (now holds `m2_store_paths` and `auth_accounts`; `tests/contracts/conftest.py` removed); `tests/test_shared_auth_fixtures.py`; `tests/contracts/auth.py` and `tests/contracts/test_auth_fixtures.py` (`LoginResponse`); `docs/AUTH_DESIGN.md`; and related lines in `docs/M2_API_CONTRACT.md`, `docs/DATA_MODEL.md`, `docs/examples/m2.json`, `docs/milestones/M2.md` and this record.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Address the six PR #106 review findings and align login with the Figma sign-in screen.
- Influence: Claude wrote the code, tests and document changes: redaction of passwords from 422 `msg` and `ctx`; moving the fixtures to the shared conftest; a route-level pre-check dependency so an inactive customer with an invalid body gets 403 rather than 422; the ownership workflow from a clean setup naming #107 and #108; the agreed-policy table with alternatives; the Figma findings; and a single `POST /auth/login` returning `role` for every role, replacing the separate staff login.
- Validation: The new redaction tests failed 2 of 7 before the change and passed after it. The shared-fixture test failed with "fixture 'm2_store_paths' not found" before the move and passed after it. The login-response test failed with an import error before `LoginResponse` existed and passed after it. A probe app on the pinned FastAPI showed an inactive customer's invalid quantity returned 422 with identity-only authentication and 403 with the pre-check dependency, while malformed JSON still returned 422 first. With Python 3.12, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 425 tests with the committed-data guard; `python -m compileall -q app`, `git diff --check` and a local Markdown link/anchor check passed; `data/` was unchanged. Only the Figma sign-in screen was checked.
- PR or commit: [PR #106](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/106); branch `docs/78-auth-design`, review follow-up commit.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read these changes and can explain them. This is his own statement, not an agent check. PR #106 was reviewed by teammates and merged on 2026-11-19.

### Issue 91: checkout service and durable order receipts

- Student: Thomas Chen (`Tc2006415`), implementation assignee for [#91](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/91).
- Artifacts: order models, JSON repository, checkout service, workflow lock and storage error, empty order seed and path configuration, checkout/repository tests and test fixtures, README, setup guides, M2 API/data/testing documentation and milestone evidence.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas confirmed the first PR scope, the shared workflow lock and equal treatment of foreign carts and receipts. Codex wrote the implementation, tests and documentation. Agent review identified a mutable collection inside returned snapshots, a reset exception mismatch and a foreign-receipt error difference during a cart-store outage. Regression tests reproduced these cases before correction.
- Validation: On Python 3.12 the baseline suite had 425 passing tests. The initial repository and checkout test runs each failed on missing implementation modules. The first full run after implementing the feature found four existing restaurant tests affected by eager order fixture creation. After limiting file initialization to tests that request it, `python -m compileall app` succeeded and `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed all 461 tests, including the committed-data guard. Of these, 36 exercise the new repository and service. They use real temporary order storage with customer, cart, authorization and catalog doubles. Full HTTP integration and human review are pending.
- Issue/branch: #91, `feature/91-checkout-order` (first implementation change).
- Student review status: Thomas confirmed the design. Student review of the implementation and individual understanding remain pending.

### PR #111 review follow-up: quantity range and cart reset documentation

- Student: Thomas Chen (`Tc2006415`), #91 assignee. Gwantana Kiboigo requested the changes in [the PR review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/111#pullrequestreview-5985221321).
- Artifacts: `app/schemas/order.py`, `tests/contracts/m2.py`, `tests/test_checkout_service.py`, and the reset example and step 5 in `docs/M2_API_CONTRACT.md`.
- Label: `AI-GENERATED`. AI tool: OpenAI Codex.
- Purpose and influence: Thomas chose to preserve the cart's accepted quantity range. Codex wrote the exact money conversion and regression test and revised the reset documentation to match the service's fresh-read behavior.
- Validation: The new checkout test first failed during money formatting, then exposed the same digit limit in the contract model's parser. After both fixes it verified the exact total, receipt reload, and replay. `python -m pytest -q tests/test_checkout_service.py tests/test_order_repository.py tests/contracts` passed 67 tests. With `REQUIRE_BROWSER_TESTS=1`, `python -m pytest -q` passed 462 tests. `python -m compileall app` and `git diff --exit-code -- data/` succeeded.
- PR: [#111](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/111). Student review of the revision and peer re-review are pending.

### Entry 55: Regression coverage for issue #102

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue coordinator.
- Artifact: `app/api/errors.py`, credential/restaurant/isolation tests under `tests/`, `.github/workflows/ci.yml`, `docs/AUTH_DESIGN.md`, `docs/FIRST_TIME_SETUP.md`, `docs/TESTING.md`, `docs/milestones/M2.md`, this entry and the task PR.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address the documented cross-field disclosure and keep M1 catalog coverage and isolated storage ready for M2 integration.
- Influence: Codex continued the task branch's existing edits, wrote the regression and targeted handler fix, adapted write-failure assertions for the shared store fixtures, and documented observed and pending verification.
- Validation: The cross-field regression failed on the original handler and passed after the fix. Five isolation checks failed with the original fixtures and passed with automatic M2 paths. The final local backend suite passed 400 tests, and a scratch combination with PR #109 passed 413 backend tests. Compilation and local data-guard checks passed. Browser launch in the local environment failed because Chromium could not open a Unix socket. GitHub CI results are tracked in the task PR.
- PR or commit: [Issue #102](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/102), [PR #106 review finding](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/106#pullrequestreview-5984850396), and branch `chore/102-regression-coverage`.
- Student review status: Pending. Gwantana's review and a teammate's approval are still required.

### Entry 56: PR #110 credential redaction review follow-up

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue coordinator and requester. Thomas Chen (`Tc2006415`) identified the two cases in review.
- Artifact: `app/api/errors.py`, `tests/test_credential_redaction.py`, `docs/AUTH_DESIGN.md`, `docs/milestones/M2.md` and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address Thomas's findings about passwords in rejected input and in escaped validator diagnostics.
- Influence: Codex wrote both regression tests and updated the shared 422 handler to redact equal input values and scrub literal and `repr`-escaped password text from diagnostics.
- Validation: `python -m pytest -q tests/test_credential_redaction.py` showed two failures and eight passes before the fix. The focused credential and validation-error suite passed 35 tests after the fix, and `python -m pytest -q --ignore=tests/browser` passed 402 tests. Compilation, the local data guard and `git diff --check` passed.
- PR or commit: [PR #110](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110) and [Thomas's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110#pullrequestreview-5985133060).
- Student review status: Pending for the follow-up.

### Entry 57: PR #110 second credential redaction review follow-up

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and issue coordinator. Thomas Chen (`Tc2006415`) identified both cases in review.
- Artifact: `app/api/errors.py`, `tests/test_credential_redaction.py`, `docs/AUTH_DESIGN.md`, `docs/milestones/M2.md` and this entry.
- Label: `AI-GENERATED`.
- AI tool: Codex.
- Purpose: Address Thomas's follow-up findings about passwords embedded in rejected values and short passwords changing standard error wording.
- Influence: Codex wrote the two regression tests and changed the shared handler to mask input strings containing a submitted password and preserve canonical fixed diagnostics. Custom messages and error context still undergo redaction.
- Validation: `python -m pytest -q tests/test_credential_redaction.py` showed two failures and 10 passes before the fix. The focused credential and validation-error suite passed 37 tests after the fix, and `python -m pytest -q --ignore=tests/browser` passed 404 tests. Compilation, the local data guard and `git diff --check` passed.
- PR or commit: [PR #110](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110) and [Thomas's second review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110#pullrequestreview-5985366789).
- Student review status: Pending for the follow-up.

### Entry 58: Shared frontend JSON transport for issue #98

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue assignee and requester. Student design and implementation review is pending.
- Artifact: `frontend/api-client.js`, the discovery and restaurant management frontend scripts and HTML entry points, `tests/browser/test_frontend_browser.py`, `tests/browser/test_api_client_browser.py`, `tests/test_frontend.py`, the M2.3 evidence in `docs/milestones/M2.md`, and the PR description.
- Label: `AI-GENERATED`.
- AI tool: Codex (implementation and original evidence); ChatGPT (post-merge evidence reconciliation).
- Purpose: Identify and improve a concrete frontend integration boundary for M2 §5.
- Influence: Codex compared page-local, transport-only, and endpoint-specific client designs. It extracted shared JSON request handling while keeping status feedback, field validation and retry decisions with the pages. Codex wrote the characterization checks, adapted the static asset checks, and drafted the decision and verification evidence. Following [Thomas Chen's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/112#pullrequestreview-5985511805), Codex added caller-supplied header forwarding and a browser regression test. It also integrated `main`, preserved the checkout provenance, and renumbered the entry to avoid duplicating PR #110's Entry 56. ChatGPT subsequently verified the recorded GitHub CI, reviewer approval and merge commit and updated the evidence text; no new feature code or tests were generated in this documentation follow-up.
- Validation: With Python 3.12, `REQUIRE_BROWSER_TESTS=1` and Chromium headless shell 153, 42 focused tests passed against the original frontend with the characterization cases. The original refactor passed 428 tests with no skips. A Node probe checked propagation of an abort during response-body reading without a retry. The review follow-up test failed because Chromium sent no `Authorization` header before the fix and passed after it. The updated branch passed all 466 tests, application compilation, a JavaScript syntax check, the committed-data guard and whitespace checks.
- PR or commit: [PR #112](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/112) for [issue #98](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/98), merged on 2026-11-20 at [`a9a3324`](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/a9a332464531e20659edb9df69cef31a2ecf6d94). [CI](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44645196844) succeeded on the reviewed head.
- Student review status: Gwantana's personal design/implementation walkthrough and understanding confirmation remain pending. Thomas first [requested changes](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/112#pullrequestreview-5985511805) and then [approved the updated PR](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/112#pullrequestreview-5985673859); merge and green CI are linked above. These GitHub facts do not establish personal student review.

### Entry 59: PR #110 merge-conflict and isolation review follow-up

- Student(s): Gwantana Kiboigo (`gwan-kib`), PR #110 author and requester; Thomas Chen (`Tc2006415`) supplied the review findings.
- Artifact: `tests/conftest.py`, `tests/test_test_isolation.py`, `docs/TESTING.md`, `docs/FIRST_TIME_SETUP.md`, `docs/milestones/M2.md`, `tests/browser/test_frontend_browser.py`, this file and integration of PR #110 with current `main`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT (OpenAI).
- Purpose: Resolve Thomas's PR #110 review conflicts with #111 and preserve the later merged frontend integration changes.
- Influence: Combined the branches without discarding either set of changes. Isolated all M2 paths automatically while retaining the order repository's missing-file semantics: only the opt-in `m2_store_paths` fixture creates `orders.json`. Preserved the checkout tests/commands, provenance from both branches, and browser and milestone additions.
- Validation: Inspected current PR #110 and main sources and the review requirements. Automated tests and GitHub Actions must be checked on this combined revision; no passing test result is claimed here.
- PR or commit: [PR #110](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110); [Thomas's latest review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/110#pullrequestreview-5985546961).
- Student review status: Pending. Owner should review the integration and re-request peer approval.

### Entry 60: Cart storage, create/retrieve cart and add item to cart

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #85 and #86.
- Artifact: `app/schemas/cart.py`, `app/repositories/cart.py`, `app/services/cart.py`, `app/services/catalog.py`, `app/core/config.py` (`get_carts_data_path`), `data/carts.json`, `tests/test_cart_repository.py`, `tests/test_cart_service.py`, and cart lines in `docs/FIRST_TIME_SETUP.md` and `docs/DATA_MODEL.md`. `app/core/storage.py` and `app/core/workflow.py` are byte-identical copies of the files in Thomas Chen's PR #111 so both PRs share one workflow lock and storage-failure type.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement the backend of #85 (create or retrieve the active cart) and #86 (add a menu item) against the M2 contract, and give checkout (#91) a real `CartAccess` with `get_cart` and `reset_after_order`.
- Influence: Claude wrote the tests first and then the cart record/request/view models, the JSON repository (one cart per customer, collision-checked UUIDs, validation, atomic save), a read-only catalog adapter over the restaurant repository, and the service rules: active customer required for create/add, cart must exist, recovery-pending carts cannot be edited, restaurant and item must exist with the item under that restaurant and available, one restaurant per cart, repeated adds increment the line, revision increases once per change, prices and totals come from current menu data in integer cents. Sreeram chose to build #85 and #86 at the service/repository level before the customer sign-in work.
- Validation: Both new test modules first failed collection because the cart modules did not exist; after implementation the 32 cart tests passed. With Python 3.12, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 457 tests with the committed-data guard. HTTP routes, real customer records and authentication are not implemented, so no API test exists yet; tests use the M2 contract's fake customers and a receipt double.
- PR or commit: [PR #113](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/113); branch `feature/85-86-cart`.
- Review follow-up: Thomas Chen (`Tc2006415`) requested three changes on PR #113. Claude wrote failing regression tests for each, then: built the priced response before saving, so a failed catalog or receipt read leaves `carts.json` byte-for-byte unchanged (add and create); moved the mixed-restaurant check before restaurant/item existence, as the contract's precedence requires; and replaced the cart's money formatter with checkout's exact `cents`/`money`, so totals longer than Python's integer-text limit match checkout. A concurrent-create test checks that eight simultaneous creates give one cart. Five new tests failed before the changes; all 38 cart tests passed after. The merge of `main` (#111) kept both data-path accessors, both store rows and both provenance contributions. Second review round: Thomas found that a receipt owned by another customer could expose its order ID or block an edit, and that a repeated add crossing Python's 4300-digit integer-text limit failed to save and left a temporary file. Claude added four failing regression tests, then made the service check that a receipt belongs to the cart's customer (a mismatch is a `CartDataError`, revealing no order ID and writing nothing), wrote carts with Pydantic's serializer, read integers through `Decimal` so quantities of any length reload exactly, and broadened save cleanup so every failed save removes its temporary file. All 42 cart tests passed after the change; `main` (#112) was merged again, keeping both provenance entries. Third review round: Thomas showed that checkout could save an order with such a quantity and empty the cart, but a fresh order repository could not read it back, so a retry failed. Claude added an integration test with the real cart and order repositories (it failed with "number out of range"), then changed Thomas's order reader in `app/repositories/order.py` to parse integers through `Decimal` before the same strict `Order` validation. The test now confirms the exact quantity reloads, the cart is empty, and a retry returns the original order ID; Thomas's checkout and order tests still pass.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 61: Customer registration, sign-in, profile read and update

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #79, #80, #81 and #82.
- Artifact: `app/schemas/customer.py`, `app/repositories/customer.py`, `app/services/customer.py`, `app/services/auth.py`, `app/api/auth.py`, `app/api/routes/customers.py`, `app/core/security.py`, `app/core/json_file.py`, data-path accessors in `app/core/config.py`, the router registration in `app/main.py`, `data/customers.json`, `data/sessions.json`, `tests/test_customer_accounts_api.py`, `tests/test_customer_repository.py`, and account lines in `README.md`, `docs/FIRST_TIME_SETUP.md` and `docs/DATA_MODEL.md`.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement #79–#82 as designed in `docs/AUTH_DESIGN.md` (#78), including the bearer-token identity that the profile routes and later #84 protection need.
- Influence: Claude wrote the code and tests: strict registration and profile models (trimmed text, email check, 8–128 character passwords, no role/status/ID fields), a customer repository with case-insensitive unique emails rechecked under its lock, Argon2id hashing via pwdlib, random tokens stored as SHA-256 digests with a 24-hour expiry, `POST /auth/login` with identical errors for unknown email and wrong password, `get_current_principal` (401) plus customer-role and active-customer pre-checks (403) that run before body validation, and profile updates limited to name and delivery address with the active check repeated under the workflow lock. Staff login through the same `POST /auth/login` was added in the first review follow-up below; creating staff accounts is #107.
- Validation: `tests/test_customer_accounts_api.py` was written first and failed collection (`No module named 'app.api.auth'`); after implementation all 42 API tests passed. `tests/test_customer_repository.py` (6 tests) was added after implementation as repository-level evidence, so it did not fail first. With Python 3.12, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed with the committed-data guard; committed `data/` files other than the two new empty stores were unchanged.
- PR or commit: [PR #114](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/114); branch `feature/79-82-customer-accounts`.
- Review follow-up: Thomas Chen (`Tc2006415`) reviewed PR #114. Claude wrote 11 failing regression tests, then: reserved staff emails at registration, checked under the account-email lock that staff provisioning (#107) must also hold (`data/staff.json` added as `[]`); dropped raw request input from 422 responses on `/customers` and `/auth/login`, so text or form bodies cannot echo a password; made `POST /auth/login` sign in restaurant users and administrators from the staff store with a `staff` session; required timezone-aware session times with expiry after issue; turned unusable stored password hashes into the documented JSON 500; restricted staff roles to `restaurant_user` and `administrator`; and pointed both setup guides' manual-test commands at disposable copies of every store. The shell loop was run; the PowerShell loop was checked by reading only. All account, redaction and validation-error tests passed after the changes.
- Second review follow-up: Gwantana Kiboigo (`gwan-kib`) reviewed revision `75d53df`. Claude wrote 3 failing regressions, then dropped raw request input from 422 responses for every `/customers…` and `/auth…` path (so a text or form body sent to `PATCH /customers/me` cannot echo a password), and made the staff store reject two records whose emails match case-insensitively (login returns the JSON 500 and writes no session). #82's cross-service regression is in PR #115, so #82 closes with #115 rather than with this PR.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 62: Resolve PR #114 merge conflicts after cart foundation #113

- Student(s): Gwantana Kiboigo (`gwan-kib`), who requested the integration; the customer implementation remains owned by Sreeram Nara (`SreeramNara`).
- Artifact: `app/core/config.py`, `docs/DATA_MODEL.md`, `docs/FIRST_TIME_SETUP.md`, `docs/PROVENANCE.md`, and the integration commit on `feature/79-82-customer-accounts`.
- Label: AI-GENERATED
- AI tool: ChatGPT (OpenAI).
- Purpose: Resolve overlapping changes after PR #113 merged into `main` while retaining cart and customer account functionality.
- Influence: ChatGPT assembled a merged tree preserving cart, customer, session and staff configuration accessors, both sets of implemented-store descriptions, disposable data setup instructions and both provenance entries. No application business rules were rewritten.
- Validation: Compared the overlapping files and unchanged feature paths against both PR heads. Integrated CI and final merge are checked separately; this entry does not claim student understanding.
- PR or commit: [PR #114](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/114), following merged [PR #113](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/113).
- Student review status: Pending confirmation by the responsible students.

### Entry 63: Deactivate account and protected cart routes

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #83, #84, #85, #86 and #90.
- Artifact: `app/api/routes/carts.py`, the deactivate route in `app/api/routes/customers.py`, `CustomerService.deactivate` in `app/services/customer.py`, router registration in `app/main.py`, `tests/test_cart_api.py`, and cart/deactivate lines in `README.md` and `docs/FIRST_TIME_SETUP.md`. The branch combines PRs #113 and #114, which it builds on.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Connect the cart service (#113) to customer sign-in (#114) so the cart works through the API, and add account deactivation, for the M2 customer-to-cart workflow.
- Influence: Claude wrote the API tests first, then: `POST /customers/me/deactivate` (sets inactive under the workflow lock, keeps ID/cart/orders, repeat is 200); `PUT /customers/me/cart` (201 new / 200 existing), `GET /customers/me/cart` (never creates; inactive customers may read) and `POST /customers/me/cart/items`, wired to the real customer, cart, restaurant-catalog and order-receipt stores; customer-role checks on all of them and active-customer pre-checks on writes, so an old token cannot change the cart after deactivation, even with an invalid body; and one mapping from cart-service outcomes to the contract's 401/403/404/409/500 messages.
- Validation: The 25 tests in `tests/test_cart_api.py` failed before the routes existed and passed after. The unavailable-item case overrides the catalog dependency because menu availability (#94) is not on `main` yet. With Python 3.12, `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 581 tests with the committed-data guard.
- PR or commit: [PR #115](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/115); branch `feature/83-84-cart-routes`.
- Review follow-up: Thomas Chen (`Tc2006415`) requested changes on PR #115. Claude added failing regression tests and then: priced every cart line, and validated added items, from one restaurant menu snapshot (`get_menu`, also added to the contract's `FakeCatalog`), so concurrent menu updates cannot mix prices in one response; declared `CartView` as the 201 body of `PUT /customers/me/cart`; and merged the #113 and #114 review fixes (order reader, staff roles, staff login, setup guides). A cross-service test keeps customer and cart IDs and the saved order snapshot unchanged after a profile update, and a staff record claiming the customer role cannot reach the cart (it already passed with the #114 fix). #83, #86 and #90 stay open: checkout-route denial needs Thomas's checkout route, and real-store unavailable-item tests need #109. Gwantana's PR #110 had used entries 55–57, so these entries were renumbered 60–62.
- Second review follow-up: Gwantana Kiboigo (`gwan-kib`) reviewed revision `cadef88`. Claude wrote failing regressions, then added `CustomerService.active_customer_for`, the resolver the checkout route must pass to `CheckoutService`: it returns the stored customer (with `id` and `delivery_address`) and raises `CustomerInactiveError` for an inactive account, inside checkout's workflow lock. A test signs in, fills the cart, deactivates, and checks that checkout with the old principal is refused with customer, cart and order files unchanged; the cross-service test now uses the same resolver. Checkout now prices every order line from one `get_menu` snapshot (contract text and `CatalogAccess` updated), with a changing-menu regression showing one menu read and one consistent total. The HTTP 403 from a real checkout request still needs Thomas's checkout route, so #83 stays open.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 64: Integrate PR #115 with merged account and cart foundation

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and integrator; original PR #115 implementation and its validation remain credited to Sreeram Nara (`SreeramNara`).
- Artifact: Integration of PR #115 on `feature/83-84-cart-routes`, `docs/DATA_MODEL.md`, and `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`
- AI tool: ChatGPT (OpenAI).
- Purpose: Combine the reviewed account-deactivation and protected-cart features with already merged PRs #113 and #114 without undoing either implementation.
- Influence: ChatGPT constructed a merge tree retaining the current `main` store configuration and account documentation while adding the cart HTTP routes, checkout customer resolver, menu snapshot fixes, regression tests and feature documentation from PR #115. The two different provenance entry 62s were preserved by renumbering this PR's entry to 63; this entry records the integration.
- Validation: The file differences and preserved tree paths were inspected prior to integration. Passing CI and merge outcome are verified separately; no student understanding or manual testing is claimed.
- PR or commit: [PR #115](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/115) following [PR #113](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/113) and [PR #114](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/114).
- Student review status: Pending confirmation by responsible students.

### Entry 65: Menu availability and legacy compatibility (#94)

- Student(s): Thomas Chen (`Tc2006415`), issue owner.
- Artifact: Menu schemas, restaurant service and routes, availability and regression tests, API/data contract and setup guides on the #94 branch.
- Label: `AI-GENERATED`
- AI tool: Codex.
- Purpose: Implement the catalog portion of #94. Thomas chose to materialize omitted legacy flags on a successful full-store save.
- Influence: Codex wrote the implementation, tests and documentation. Explicit flag changes use an injected restaurant permission check pending the shared staff identity implementation.
- Validation: In the isolated worktree, 407 baseline tests passed. The initial new test run had 6 expected failures and 7 passes. After implementation all 13 focused tests passed. Compilation passed and the full browser-required suite passed 420 tests with committed data intact. Real staff login, cart and checkout integration and cross-workflow locking are pending.
- PR or commit: Initial catalog implementation at `0f55371`, [PR #109](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/109).
- Student review status: Implementation review and peer feedback pending.

### Entry 66: Integrate menu availability with authentication, cart and checkout

- Student(s): Thomas Chen (`Tc2006415`), issue owner.
- Artifact: Menu authentication, restaurant service, catalog adapter, API and integration tests, regression fixtures, setup guides, API contract and M2 evidence.
- Label: `AI-GENERATED`
- AI tool: Codex.
- Purpose: Integrate #94 with the shared staff, cart and checkout implementation from main.
- Influence: Codex resolved the documentation conflicts, connected bearer identity and staff ownership to menu writes, applied the shared workflow lock, and wrote the integration tests and documentation.
- Validation: After merging main, 9 of 18 focused tests failed before the integration. The final focused run passed 19, including a concurrent disable and checkout. The complete browser-required suite passed 636 tests. Compilation and committed-data checks passed.
- PR or commit: [PR #109](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/109).
- Student review status: Responsible student walkthrough and human review pending.

### Entry 67: Restaurant management authorization review fixes

- Student(s): Thomas Chen (`Tc2006415`), issue owner. Gwantana Kiboigo supplied the [requested changes](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/109#pullrequestreview-6002389649).
- Artifact: Restaurant route and service authorization, staff role dependencies, regression and browser tests, setup and API documentation.
- Label: `AI-GENERATED`
- AI tool: Codex.
- Purpose: Address the unprotected restaurant create/edit operations and make the service’s staff store injectable.
- Influence: Codex wrote the fixes and tests. The reviewer identified the policy gaps and dependency change.
- Validation: Before implementation the new policy tests produced 17 failures and 4 passes. The authorization and availability tests subsequently passed together (40 tests). The browser-required full suite passed 657 tests using isolated data.
- PR or commit: [PR #109](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/109).
- Student review status: Responsible-student validation and teammate re-review of the fixes pending.

### Entry 68: Shared JSON-array store helper (architectural improvement)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #96.
- Artifact: `app/core/json_file.py`, `app/repositories/cart.py`, the reader in `app/repositories/order.py`, `tests/test_json_file.py`, two monkeypatch targets in `tests/test_cart_repository.py` and `tests/test_cart_service.py`, and a convention sentence in `docs/DATA_MODEL.md`.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Remove a design weakness exposed by Sreeram's M2 work and its reviews: each repository had its own copy of JSON reading and atomic saving, and defects found by Thomas Chen in PR #113 (a temporary file left after a serialization failure, and integers past Python's 4300-digit text limit) had to be fixed separately in the cart and order repositories while the shared helper used by customers, sessions and staff still had the integer defect.
- Influence: Claude proposed consolidating on one helper rather than a generic repository base class (larger change across owners) or leaving per-repository copies (the cause of the repeated defects). It made `app/core/json_file.py` read with exact integers and write with Pydantic's serializer, cleaning up on any failure; moved the cart repository's read and save onto it; and made the order reader use the shared `loads_exact` instead of its own copy. The order write path and the restaurant repository were left to their owner.
- Validation: Before the change, the existing cart, customer, order and checkout-integration tests passed (120, characterization) and the new helper test for a 5,001-digit integer failed. After the change, `tests/test_json_file.py` and the same suites passed (128). `pyflakes` reported no unused imports. The diff removes 57 lines and adds 32 in `app/`.
- PR or commit: [PR #116](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/116), branch `feature/96-shared-json-store`.
- Review follow-up: Gwantana Kiboigo (`gwan-kib`) requested changes on PR #116. Claude wrote failing regressions, then made `loads_exact` decode bytes strictly as UTF-8 (so a UTF-16 or UTF-32 store is the store's error instead of being silently accepted and later rewritten), and made `write_json_array` raise the store's error even when deleting its temporary file also fails, noting in the message that the temporary file may remain. The branch was first synced with `main` after #115 merged; the final merge later incorporated #109 and renumbered this disclosure to avoid overwriting the existing entry 66.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 69: Integrate shared JSON helper with merged menu availability
- Student(s): Gwantana Kiboigo (`gwan-kib`), integration requester; Sreeram Nara remains the owner of the #96 implementation.
- Artifact: Merge resolution of [PR #116](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/116) into the current `main` after [PR #109](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/109); `docs/DATA_MODEL.md` and `docs/PROVENANCE.md`.
- Label: `AI-GENERATED`
- AI tool: ChatGPT (OpenAI).
- Purpose: Preserve PR #109's restaurant authorization/menu availability and provenance entries while integrating the reviewed JSON helper improvement.
- Influence: ChatGPT reconciled the two documentation files, retained main's entries 65–67, numbered Sreeram's original #96 disclosure 68, and constructed the integration merge commit with the unchanged feature code and current main as parents.
- Validation: Inspected the compared file lists and overlapping documentation changes; CI and final merge outcome are checked separately, and no student code-understanding claim is made.
- PR or commit: [PR #116](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/116).
- Student review status: Pending responsible-student confirmation.

### Entry 70: Staff account provisioning command

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #107.
- Artifact: `app/scripts/create_staff_account.py`, `app/scripts/__init__.py`, `app/services/staff.py`, the write methods in `app/repositories/staff.py`, `tests/test_staff_provisioning.py`, and staff-account instructions in `docs/FIRST_TIME_SETUP.md`, `docs/QUICK_SETUP.md` and `README.md`.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Let the team create restaurant users and administrators, which have no public sign-up, so staff can sign in for the M2 demo and menu-availability work (#94).
- Influence: Claude wrote the tests first, then a provisioning service and an argparse command (`create`, `assign`) that reads the password twice with a hidden prompt, applies the customer password and email rules, stores only an Argon2id hash, rejects unknown restaurants and administrators with restaurants, keeps emails unique across customers and staff under the shared account-email lock, and never prints the password.
- Validation: `tests/test_staff_provisioning.py` first failed with `No module named 'app.scripts'`; after implementation its 13 tests passed. The real command was also run through `python -m` on disposable copies of the data files: it created a manager for `restaurant-001`, `POST /auth/login` returned 200 with role `restaurant_user`, and `data/` was unchanged. The PowerShell form of the commands was not run.
- PR or commit: [PR #117](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/117), branch `feature/107-staff-provisioning`.
- Review follow-up: Gwantana Kiboigo (`gwan-kib`) requested changes on PR #117. Claude wrote two regressions that run a second process holding the account lock (`tests/account_lock_holder.py`); with a thread-only lock both failed (a duplicate email was accepted, and a concurrent assignment was lost). Claude then replaced the in-process `ACCOUNT_EMAIL_LOCK` with `app/core/account_lock.py`, a thread lock plus a `filelock` lock file beside the customer store (new pinned dependency `filelock==3.20.0`), held by every customer write and every staff write; made `assign` read, check and update the latest stored record in one locked step (`StaffRepository.update_by_email`); and reordered the first-time setup guide so staff accounts are created while the disposable overrides are set, before starting the server, with the overrides cleared last. The reordered shell commands were run on disposable copies (manager login 200 `restaurant_user`, a customer registration with the administrator's email 409, `data/` unchanged); the PowerShell commands were checked by reading only.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 71: Integrate staff provisioning with merged JSON helper

- Student(s): Gwantana Kiboigo (`gwan-kib`), requester and integrator; Sreeram Nara (`SreeramNara`) remains responsible for the #107 implementation.
- Artifact: Conflict resolution for [PR #117](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/117) on `feature/107-staff-provisioning`, including `docs/DATA_MODEL.md`, `docs/PROVENANCE.md` and the merge of shared JSON helper changes from `main`.
- Label: `AI-GENERATED`
- AI tool: ChatGPT (OpenAI).
- Purpose: Integrate reviewed staff account provisioning with the merged shared JSON-array helper (#96) and menu authorization (#94), without dropping either team's work.
- Influence: ChatGPT constructed a merge tree retaining PR #117's implementation and the latest `main` source changes, combined non-overlapping data-model edits, preserved the existing provenance entries 65–69, retained Sreeram's entry 70, and added this integration entry. No application business logic was rewritten as part of conflict resolution.
- Validation: Compared both branches against their common ancestor and verified the overlapping documentation edits; subsequent CI and merge outcome are verified separately, and this does not claim student understanding.
- PR or commit: [PR #117](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/117).
- Student review status: Pending responsible-student confirmation.

### Issue #88: Remove an item from the active customer's cart

- Student(s): Thomas Chen (`Tc2006415`), live assignee of #88 and requester.
- Artifact: `app/services/cart.py`, `app/api/routes/carts.py`, `tests/test_cart_remove.py`, `README.md`, `docs/M2_API_CONTRACT.md`, `docs/DATA_MODEL.md`, both setup guides, `docs/milestones/M2.md`, and `docs/superpowers/plans/2026-11-20-remove-cart-item.md`.
- Label: `AI-GENERATED`
- AI tool: ChatGPT (OpenAI), through Codex.
- Purpose: Check #88's dependencies and implement removal after Thomas authorized the recommended interview choices if blockers were cleared.
- Influence: Codex checked live issue/dependency/PR state, extended the shared cart service and protected router, wrote the tests before implementation, and updated documentation. Removal preserves IDs and other quantities, recalculates exact current totals before atomic save, increments revision once, releases the last line's restaurant binding, and respects active-customer and purchased-revision recovery checks. Existing repositories, pricing, auth and storage formats are reused.
- Validation: On Python 3.12.10 in the isolated worktree, the shared environment initially failed test collection because `pwdlib` was absent. A worktree-local `.venv` was created and installed from `requirements.txt` and `requirements-dev.txt`; `python -m playwright install chromium` completed. The required-browser baseline passed 617 tests. Before implementation, `.venv\Scripts\python.exe -m pytest -q tests/test_cart_remove.py --tb=short` failed all 30 new cases for the absent DELETE route/service. After implementation, `.venv\Scripts\python.exe -m pytest -q tests/test_cart_remove.py tests/test_cart_api.py tests/test_cart_service.py tests/test_cart_repository.py tests/test_cart_checkout_integration.py` passed 106 tests. `.venv\Scripts\python.exe -m compileall -q app` passed; `$env:REQUIRE_BROWSER_TESTS='1'; .venv\Scripts\python.exe -m pytest -q` passed 647 tests with no skips. `git diff --check`, `git status --porcelain --untracked-files=all --ignored -- data/`, and `.venv\Scripts\python.exe -m pip check` passed with no data changes or broken requirements.
- Limits: Live Canvas and full board fields were inaccessible; the issue displayed Thomas/Todo and the native blocker #77 was closed. #78 and PRs #105/#106/#113/#114/#115 were also verified closed/merged. Initial unavailable-line tests used the catalog seam. Publication integration incorporates merged #94 and exercises manager-authorized availability updates and removal against real isolated stores, including the last unavailable line. No manual browser workflow or hosted CI run is claimed. Agent review does not replace a teammate's review or establish Thomas's understanding.
- PR or commit: [PR #123](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/123), implementation commit `55f8e94` on `feature/88-remove-cart-item`. Publication integrates `67417bb` (PRs #109/#116), then `aaca156` (PR #117). CI status is recorded on the PR; no merge into main, issue closure or board update is claimed.
- Review-feedback check and refresh: Thomas requested a review check and current CI verification. GitHub returned no submitted reviews, inline review comments or conversation comments on PR #123. Codex integrated `9474129` (shared pricing and account frontend) and `c2d4aa8` (order details), retaining both sides of provenance and README conflicts. The #88 record was moved beside its original integration records to preserve main's later append area. No reviewer request, peer approval or new removal behavior is claimed. The focused cart/checkout command passed 130 tests; the first integrated full suite passed 735 tests. On the order-details integration tree, `.venv\Scripts\python.exe -m compileall -q app` and `$env:REQUIRE_BROWSER_TESTS='1'; .venv\Scripts\python.exe -m pytest -vv -o faulthandler_timeout=30` passed, with 766 tests in 44.88 seconds and no skips. `git diff --check`, the committed-data guard and `pip check` were clean. Hosted CI is tracked on PR #123. Main subsequently advanced to `0d812e3` (#87 quantity updates); Codex preserved that implementation and the existing #88 removal method/route while resolving their shared-file conflicts. A follow-up agent review found no integration defects. The combined focused suite passed 148 tests; the final required-browser suite passed 784 tests in 47.06 seconds with no skips. Compilation, dependency, whitespace and committed-data checks passed. Human review remains pending.
- PR #117 integration: Main advanced during publication, causing another provenance-only conflict; both records were retained. Installed the newly pinned `filelock==3.20.0`. One Windows full-suite run stopped making progress and was terminated; the nearby 50-test menu group passed independently. With `REQUIRE_BROWSER_TESTS=1`, `.venv\Scripts\python.exe -m pytest -vv -o faulthandler_timeout=30` passed all 715 tests in 34.35 seconds without a timeout or skip. No product change was made for the unreproduced stall. Compileall, pip check, diff check and the data guard passed. Hosted CI is reported separately on PR #123.
- Publication integration validation: After merging main, the focused removal run reported 1 failure and 29 passes because the failure-injection target had moved with #96. The test now injects the failure at `app.core.json_file.os.replace`. Availability tests now call the real staff-authorized PATCH route and include last-unavailable-line removal. The combined removal/cart/menu-availability/JSON-helper command passed 138 tests; `.venv\Scripts\python.exe -m compileall -q app` passed and `$env:REQUIRE_BROWSER_TESTS='1'; .venv\Scripts\python.exe -m pytest -q` passed 700 tests without skips. Diff and committed-data checks were clean. A read-only integration review found no defects and independently passed all 31 removal tests. No production removal behavior needed changing during integration.
- Agent review: A separate read-only Codex reviewer inspected all changed/new files and reported no actionable findings. Its independent `python -m pytest -q tests/test_cart_remove.py` run passed all 30 tests; diff check and data guard were clean. This is automated review, not human peer approval.
- Student review status: Pending Thomas's explanation and validation, human teammate feedback, and integration.

### Entry 72: Share exact pricing across cart views and checkout (#97)

- Student: Thomas Chen (`Tc2006415`), issue owner.
- Artifact: `app/core/pricing.py`, cart and order schemas, cart and checkout services, test imports, the pricing characterization in `tests/test_cart_api.py`, and [M2.1 receipt evidence](milestones/M2.md#decision-receipt-m21--shared-cart-and-checkout-pricing-97).
- Label: `AI-GENERATED`
- AI tool: Codex (OpenAI).
- Purpose and influence: Codex inspected the implementation and alternatives. Thomas chose the behavior-preserving arithmetic extraction and the cart repricing and receipt replay scenario. Codex wrote the test, extracted the shared type and calculations, updated consumers, and drafted the decision evidence.
- Validation: On Python 3.12, `python -m pytest -q tests/test_cart_api.py::test_cart_and_checkout_reprice_but_retry_keeps_the_saved_order tests/test_cart_service.py tests/test_cart_checkout_integration.py tests/test_checkout_service.py tests/test_order_repository.py` passed 73 tests before and after extraction. `python -m compileall app` succeeded. With `REQUIRE_BROWSER_TESTS=1`, `python -m pytest -q` passed all 618 tests. `git status --porcelain --untracked-files=all --ignored -- data/` returned no entries. The sorted generated OpenAPI JSON had the same SHA-256 before and after.
- [Issue #97 closed as completed](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/97) after Thomas’s walkthrough. Codex verified the closure against GitHub and updated this entry and the receipt. All 685 tests passed locally on the approved revision when run by file. The approved revision’s CI retry was cancelled, and [hosted CI passed on integrated main](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44876562044).
- Review follow-up: In response to [Gwantana’s review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/121#pullrequestreview-6002501869), Codex integrated main at `aaca156`, preserved entries through 71, and scoped the receipt wording to #97. The pricing characterization initially failed with `AuthenticationRequired` after integration. Codex switched its menu edits to authenticated restaurant-manager PATCH requests. The focused scenario then passed, `python -m compileall -q app` succeeded, and `python -m pytest -q` passed all 685 tests with Chromium required.
- Student walkthrough (2026-11-21): Thomas explained why the refreshed cart and new order both total $26.25, why retrying reads the saved $26.25 order after a later price change, and why the services share arithmetic while choosing their own price inputs. Codex guided the walkthrough and recorded Thomas’s explanation in the M2.1 receipt and this entry.
- Verification and integration: Codex reran `python -m pytest -q -p no:cacheprovider tests/test_cart_api.py::test_cart_and_checkout_reprice_but_retry_keeps_the_saved_order` on `848fe06` (1 passed). Gwantana [approved the revised head](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/121#pullrequestreview-6002630732) and PR #121 [merged into main](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/572368db4b0b53cf71da6d4cb379daaaa18ecdd8). The [reviewed revision’s CI run](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44861648168) records the hosted result.

### Entry 73: Customer authentication and account frontend (#99)

- Student(s): Gwantana Kiboigo (`gwan-kib`), implementation requester and responsible student; student review/understanding not yet confirmed.
- Artifact: `frontend/account.html`, `frontend/account.js`, `frontend/index.html`, `frontend/styles.css`, `tests/browser/test_account_browser.py`, `README.md`, `docs/QUICK_SETUP.md`, and `docs/FIRST_TIME_SETUP.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT (OpenAI).
- Purpose: Build the M2 customer-account browser workflow required by #99 against the existing REST API without duplicating backend authorization.
- Influence: ChatGPT generated the account page, form submission and token handling, validation/access feedback, read-only/deactivation interactions, browser test cases with mock and real API expectations, navigation and setup documentation. The interface stores the bearer token in per-tab session storage, avoids automatic retry of ambiguous writes, and keeps saved-profile checks separate from unsaved edit values.
- Validation: The existing M2 customer/auth contracts and code were inspected, and a form-disabled/data-capture bug was corrected during source review. A timing-dependent browser test failure on [run 44856849701](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44856849701) led to an explicit wait for confirmed registration before sign-in. Final behavior was verified by [GitHub Actions run 44857016144](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44857016144): Python application compilation succeeded, 629 pytest tests passed (2 unrelated Playwright warnings), and the committed application-data guard passed. Includes real isolated-data browser tests and mocked contract checks. No manual student review or student understanding is claimed.
- PR or commit: [PR #118](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/118); branch `feature/99-customer-account-frontend`.
- Review follow-up (Thomas Chen, [PR #118 change requests](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/118#pullrequestreview-6002369682)): ChatGPT added `tests/browser/test_account_review_regressions.py` and corrected `frontend/account.html` and `frontend/account.js` so password-bearing forms cannot submit before handlers load, sign-out/401 and account switches clear stale profile data and consent, profile refresh merges server changes into untouched controls, PATCH sends only locally edited fields, reads predating a write are ignored, and a first successful GET after failure populates the form. Setup documentation was adjusted accordingly.
- Review validation: The new seven regression tests **all failed** before fixes ([CI run 44858111935](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44858111935): 7 failed, 629 passed). After code fixes, six passed and the seventh revealed a Playwright assertion error about a disabled `fieldset`; the assertion was corrected to check its native `disabled` attribute (the nested controls were already correctly disabled). [CI run 44858283128](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44858283128) passed **636 tests**, Python compilation and committed-data integrity checks. This is automated evidence, not a student or peer approval.
- Student review status: Pending. The responsible student must inspect the diff, execute and explain the workflow, and obtain a teammate review before merge.

- Merge-conflict follow-up: ChatGPT reconciled this branch against `main` at commit `572368d`, retained provenance entries 65–72 from other teammates, renumbered this account record to Entry 73, and kept the updated staff-account setup and shared pricing changes. The frontend also clears a superseded profile-refresh status during writes, covered by a regression test. Passing CI and peer approval must be checked after integration.

### Issue 93: owner-scoped order details

- Student(s): Thomas Chen (`Tc2006415`), issue #93 implementation owner and requester.
- Artifact: `app/services/order_details.py`, `app/api/routes/order_details.py`, router/OpenAPI registration, `tests/test_order_details.py`, README, both setup guides, M2 API/data/testing/milestone documentation and the implementation plan.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose: Implement authenticated retrieval of an owned historical order without duplicating #91 storage or modifying #92's separate work.
- Influence: Codex inspected refreshed main `95c7c8e`, the issue and adopted contracts; wrote tests before the route/service; implemented current-customer and ownership checks under the shared lock; and documented the result. Thomas authorized implementation and PR creation after the dependency review. Order reads allow inactive customers and use the existing immutable snapshot rather than live menu/address values.
- Validation: Python 3.12.10, pinned dependencies. Baseline `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed 617 tests with two pre-existing Playwright coroutine-cleanup warnings. Before implementation, `python -m pytest -q tests/test_order_details.py` failed all 28 initial cases because the route/service/OpenAPI operation were missing; after implementation all 28 passed. Three additional boundary checks (post-auth account changes and large quantities) passed against the implemented feature. Final focused run: 31 passed. `python -m compileall app` succeeded; required-browser `python -m pytest -q` passed 648 tests with no skips or warnings. Final diff/data checks and hosted CI are recorded in the PR.
- Limits: Real checkout-created detail integration uses the production checkout service and real stores. The checkout HTTP endpoint is still absent; full HTTP checkout/detail integration remains pending #91/#101. No frontend was added. This evidence does not certify individual architectural credit or peer review.
- PR or commit: Branch `feature/93-order-details`, referencing [#93](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/93); the PR links this entry.
- Student review status: Implementation review, individual understanding and human peer review remain pending. Agent verification is not student approval.

### PR #119 review follow-up: implementation plan status

- Student(s): Thomas Chen (`Tc2006415`), requester and #93 owner; Gwantana Kiboigo (`gwan-kib`), repository owner who initiated the ChatGPT-authored/submitted review through his connected GitHub account. This attribution does not establish independent human review.
- Artifact: `docs/superpowers/plans/2026-11-20-order-details.md` and this provenance entry.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: Codex reconciled Task 4 and the execution status with the published PR, marked implementation/documentation/local verification/publication complete, and separately listed hosted CI, independent human peer review, student understanding, external #91/#101 HTTP integration and merge as pending at that revision. Application code and tests were unchanged.
- Validation: Compared the plan against commit `5b05a59`, live PR #119, its agent-submitted GitHub review and the then-current check status. Reviewed the documentation diff and checked whitespace and local Markdown links. No application tests rerun for this prose-only correction; the earlier 648-pass result belongs to the implementation revision, not a new test run.
- PR or commit: [PR #119](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/119), addressing [the inline review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/119#discussion_r4650156124).
- Student review status: The ChatGPT-authored/submitted review requested this documentation correction; it was not independent human peer review. Independent human review/approval and individual understanding remain pending.

### PR #119 follow-up: correct review attribution and CI status

- Student(s): Thomas Chen (`Tc2006415`), requester and #93 owner. The review clarification was submitted through repository owner Gwantana Kiboigo's (`gwan-kib`) connected GitHub account.
- Artifact: `docs/superpowers/plans/2026-11-20-order-details.md`, this provenance record, and the PR descriptions.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: Codex corrected the earlier inference that an authenticated GitHub review established human peer review. The documents now attribute it to ChatGPT acting on the repository owner's behalf, keep independent human review/student understanding pending, and link the verified successful CI run for `8811eea`. The correction was initially published in separate PR #122. Thomas clarified that he wanted re-review on #119, so the correction was carried directly onto `feature/93-order-details` instead.
- Validation: Read [the clarification](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/119#pullrequestreview-6002430412) and both inline comments; checked GitHub's check-run API, which reports `validate` completed successfully for `8811eea`. Reviewed the complete documentation-only diff, whitespace and local links. Application tests are not rerun for prose-only changes; no new application-test result is claimed.
- PR or commit: [PR #119](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/119), including correction commit `0c072e7`; the separate [PR #122](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/122) is superseded by the direct update.
- Student review status: Independent human peer review, approval and student understanding confirmation remain pending. Neither the agent-submitted GitHub reviews nor CI establish them.

### PR #119 review follow-up: synchronize current main

- Student(s): Thomas Chen (`Tc2006415`), requester and #93 owner. The repository owner's agent-submitted review identified the merge blocker; no independent human peer review is inferred.
- Artifact: Merge of main `9474129` into `feature/93-order-details`; conflict resolutions in `docs/PROVENANCE.md`, `docs/QUICK_SETUP.md` and `docs/milestones/M2.md`; `tests/test_order_details.py`; implementation-plan status and PR evidence.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: Codex preserved main's JSON/pricing/authentication/staff/frontend changes and all existing provenance entries while retaining #93's route/service and documentation. The snapshot integration test now signs in through the real restaurant-user login before menu/restaurant mutations, respecting the newly protected writes instead of bypassing authorization. No order-detail application behavior was changed.
- Validation: Installed current pinned requirements. Before the test adjustment, `python -m pytest -q tests/test_order_details.py` yielded 1 failed / 30 passed, with the unauthenticated menu update returning 401. After adjustment, the same command passed 31 tests. `python -m compileall app` succeeded; `REQUIRE_BROWSER_TESTS=1` with `python -m pytest -q` passed 735 tests with no skips or warnings. Whitespace and data-status checks passed; all main provenance text was verified retained, and 128 local documentation links/anchors passed. Hosted CI for the pushed merge is separate evidence in the PR.
- PR or commit: [PR #119](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/119), synchronization follow-up to review of `927a4d5`.
- Student review status: Independent human peer review, approval and student understanding remain pending; this records automated verification and agent integration work.

### Issue 87: Update a cart line's quantity

- Student: Thomas Chen (`Tc2006415`), assigned to [#87](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/87).
- Artifact: Quantity PATCH route, service, request schema, API tests, README, setup guides and M2 contract clarification on branch `feature/87-update-cart-quantity`.
- Label: `AI-GENERATED`
- AI tool: Codex (OpenAI).
- Purpose and influence: Codex implemented the endpoint and tests using the shared cart, catalog, pricing, authorization and order-receipt interfaces. Codex chose to reject an unavailable target even when the submitted quantity is the same.
- Validation: `python -m pytest -q tests/test_cart_api.py -k quantity_patch --tb=line` failed all 16 selected cases on the missing route, then passed all 16. `python -m compileall -q app` succeeded. With `REQUIRE_BROWSER_TESTS=1`, `python -m pytest -q --tb=line` passed all 701 tests.
- Review follow-up: After [peer review on PR #125](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/125#pullrequestreview-6002737142), Codex merged `main` at `9474129`, retained the #99 and #87 provenance entries, and added two characterization cases in [commit d21e482](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/d21e482). Both passed against the existing implementation. A missing target or sibling menu reference returns a generic 500 and preserves the stored cart bytes.
- Integration evidence: `python -m pytest -q tests/test_cart_api.py tests/test_cart_service.py tests/test_cart_repository.py --tb=line` passed 93 tests. In an isolated local merge with [PR #123](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/123) at `c95a8ae`, `python -m pytest -q tests/test_cart_api.py tests/test_cart_remove.py --tb=line` passed 80 tests. Both HTTP operations shared one missing-line exception and HTTP mapping in that merge.
- Student review status: Peer changes requested and addressed on the feature branch. Responsible-student walkthrough and renewed peer approval pending.

### Entry 74: Staff management sign-in and authorization browser coverage (#108)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue assignee; personal review and understanding still to be confirmed.
- Artifact: `frontend/staff-session.js`, `frontend/staff-sign-in.html`, `frontend/staff-sign-in.js`, `tests/browser/test_staff_sign_in_browser.py`.
- Label: AI-GENERATED.
- AI tool: ChatGPT.
- Purpose: Implement the assigned staff sign-in flow and browser tests for protected restaurant/menu management.
- Influence: Generated sessionStorage-based bearer transport, a sign-in page, and real-API Chromium tests for login, denial, and ownership.
- Validation: Tests added. Branch CI results to be recorded in the PR; no local complete-repository browser test was performed because the runtime cannot clone GitHub.
- PR or commit: [Issue #108](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/108), [feature branch](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/tree/feature/108-staff-sign-in).
- Student review status: Pending.

### Entry 75: Integrate staff authentication into existing frontend (#108)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue assignee; personal review and understanding still to be confirmed.
- Artifact: `frontend/app.js`, `frontend/create-restaurant.js`, `frontend/edit-restaurant.js`, `frontend/create-restaurant.html`, `frontend/edit-restaurant.html`, `frontend/styles.css`, `tests/browser/conftest.py`, `README.md`, `docs/QUICK_SETUP.md`, `docs/FIRST_TIME_SETUP.md`.
- Label: AI-REVISED.
- AI tool: ChatGPT.
- Purpose: Route management writes through the staff token, show 401/403 feedback, offer menu availability controls, and document the browser workflow.
- Influence: Updated existing browser forms, menu rendering and browser test fixtures without changing backend permission logic or persistence.
- Validation: Branch CI results to be recorded in the PR; dedicated browser tests target success, denied writes and unchanged storage.
- PR or commit: [Issue #108](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/108), [feature branch](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/tree/feature/108-staff-sign-in).
- Student review status: Pending.

### Entry 76: Clear the active customer's cart (#89)

- Student(s): Thomas Chen (`Tc2006415`), issue assignee and implementation requester.
- Artifact: `app/services/cart.py`, `app/api/routes/carts.py`, `tests/test_clear_cart.py`, `README.md`, M2 API contract, both setup guides, testing/milestone evidence, and `docs/superpowers/plans/2026-11-20-clear-shopping-cart.md`.
- Label: `AI-GENERATED`
- AI tool: Codex (OpenAI).
- Purpose: Implement authenticated, idempotent clear through the existing cart service without confusing it with checkout's conditional reset.
- Influence: Codex inspected live issue/dependencies/overlapping PRs and current main, wrote failing tests, implemented the route/service, and drafted documentation. Reused the existing repositories, active-customer dependency, workflow lock, exact totals and durable order-receipt lookup. New tests cover atomic save, repeat without writes, reference validation, ownership/state denials, reload and real checkout recovery.
- Validation: On Python 3.12, the baseline `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed 704 tests. Before implementation, `python -m pytest -q tests/test_clear_cart.py --tb=short` failed all 27 cases for missing route/service/OpenAPI; afterward all 27 passed. Agent review found a restored-cart/next-revision receipt collision; its added regression failed (200 vs 500) before the guard, then all 28 focused tests passed. `python -m compileall -q app` succeeded. Final verification used `python -u -m pytest -q --ignore=tests/test_customer_accounts_api.py -o faulthandler_timeout=30` with Chromium required (675 passed) and `python -u -m pytest -vv tests/test_customer_accounts_api.py -o faulthandler_timeout=30` (57 passed), covering all 732 cases without skips. Committed-data and staged whitespace checks passed. A prior single-process diagnostic run passed 731 cases before the added regression, but multiple full runs stalled in existing profile-validation TestClient teardown on Windows and were interrupted. The cause remains unresolved; exact commands and diagnostic limits are in the [plan](superpowers/plans/2026-11-20-clear-shopping-cart.md). No manual student testing, human peer approval or student understanding is inferred.
- PR or commit: [PR #126](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/126), branch `feature/89-clear-shopping-cart`, implementation commit `dfdb0db`, [issue #89](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/89). Published at Thomas's request; human review and merge remain pending. Remote CI results are tracked on the PR.
- Integration follow-up: Main advanced to `c2d4aa8` when #119 merged during publication. Codex merged it without rewriting history, retained both endpoint rows and all order-details provenance, and reviewed the automatic documentation merges. No clear or order-detail application behavior changed. `python -m compileall -q app` succeeded; `python -m pytest -q tests/test_clear_cart.py tests/test_order_details.py` passed 59 tests; whitespace and committed-data checks passed. Full hosted verification for the integrated revision is tracked in [PR #126 checks](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/126/checks).
- PR #126 review follow-up: At the user's request, Codex addressed [the integration review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/126#pullrequestreview-6002913897) by merging main `cf172eb` (#125 quantity updates and #124 staff sign-in). Resolved both cart modules by preserving the complete quantity implementation and clear operation, including shared imports and error mapping. Retained main documentation and every provenance entry; renumbered this entry to 76 to avoid the staff entries. Before the merge, the requested clear/cart-API/order-details suite passed 90 tests; afterward `python -m pytest -q tests/test_clear_cart.py tests/test_cart_api.py tests/test_order_details.py` passed 108 tests in 9.35s. `python -m compileall -q app`, whitespace and committed-data checks passed. PR #123 remained open at this check. Fresh hosted CI is recorded in the PR; renewed review and student understanding remain pending.
- Concurrent merge follow-up: PR #123 merged during publication, advancing main to `c2ec1c5`. Codex merged it too, retaining the complete remove-item and quantity operations alongside clear, both DELETE route shapes, combined setup/API documentation and every provenance entry. `python -m pytest -q tests/test_clear_cart.py tests/test_cart_api.py tests/test_cart_remove.py tests/test_order_details.py` passed 139 tests in 11.54s; compilation, whitespace and committed-data checks passed. Fresh hosted CI and re-review status are tracked in PR #126.
- Student review status: Thomas authorized the recommended implementation; responsible-student code review and explanation remain pending. Canvas and full live Project fields could not be reverified in this run.

### Entry 77: Real-store unavailable cart lines for #86 and #90

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #86 and #90.
- Artifact: `tests/test_cart_api.py` (`test_unavailable_line_stays_visible_priced_and_counted_through_the_real_store`) and this record.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Add the real-store evidence that kept #86 and #90 open until menu availability (#94, PR #109) merged, as requested in Thomas Chen's PR #115 review.
- Influence: Claude wrote one API test through real routes and isolated stores. After a customer adds two items, a restaurant user marks one unavailable *and* changes its price through `PATCH /restaurants/{id}/menu/items/{item_id}`. The cart read then returns 200 with that line visible as `available: false`, priced at the **new** current price and counted in the subtotal and total, as the M2 contract requires, while the cart file stays as saved (it stores only IDs and quantities). A second HTTP read and a separately constructed `CartService` with new repositories on the same files return the same view, and adding the item again is 409 `Menu item is unavailable` with the cart unchanged. No application code changed.
- Validation: The behaviour already existed on `main` (`8705f16`), so the test passed when first run; it is characterization and integration evidence, not test-first. Run against `main` from before #109 (`95c7c8e`), it failed at the availability PATCH (422), confirming it exercises the merged availability feature. `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed 820 tests on this branch.
- PR or commit: [PR #127](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/127), branch `feature/86-90-unavailable-cart-lines`.
- Review follow-up: Gwantana Kiboigo (`gwan-kib`) requested changes on PR #127. Claude changed the menu price together with availability so the test proves current-price behaviour (with a temporary catalog that kept the old price, it failed on `12.50` vs `13.00`), replaced the inaccurate "fresh application" claim with a second HTTP read plus an independently constructed `CartService` on new repositories, asserted every setup response, and linked this PR.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 78: Customer order history service

Historical service-only contribution; the endpoint integration below supersedes
its pending-auth and local-only status.

- Student(s): Thomas Chen (`Tc2006415`), assignee of [#92](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/92).
- Artifacts: `app/services/order_history.py`, `tests/test_order_history_service.py`, a temporary working plan (removed during PR review), and history additions to the M2 API contract, testing guide, M2 evidence and this record.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas requested waiting for #111 to merge, then rechecking dependencies and starting #92. Codex verified that merge, current main, issue ownership and live board/PR dependencies; wrote the history service using the existing repository and checkout's injected authorization pattern; and wrote independent persisted fixtures, service tests and documentation. No customer/auth subsystem or HTTP route was added. The service will bind #84's shared helper with `active=False`; current tests use an explicit authorization double.
- Validation: In a new Python 3.12.10 virtual environment, the required-browser baseline passed 462 tests. An earlier attempt ran before dependency installation finished and failed on missing packages; it was an environment timing failure. Before implementation, `python -m pytest -q tests/test_order_history_service.py --tb=short` failed all 19 tests because `app.services.order_history` did not exist. `python -m pytest -q tests/test_order_history_service.py tests/test_order_repository.py tests/test_checkout_service.py` then passed 56 tests. With `REQUIRE_BROWSER_TESTS=1`, `python -m pytest -q` passed 481 tests, with no skips. `python -m compileall app`, `git diff --exit-code -- data/`, `git diff --check`, and 65 local documentation-link checks passed. All Python commands used this worktree's `.venv/Scripts/python.exe`. The committed-data guard passed. Service tests do not establish real authentication or HTTP behavior.
- Setup/API impact: Both setup guides were inspected. Dependencies, configuration, seed data, entry points, default test commands and available endpoints are unchanged, so neither guide needs new operational instructions. OpenAPI remains unchanged because history is not yet an HTTP operation.
- Agent review: A separate read-only review inspected the complete change and related service/repository/auth contracts. It found no blocking defects and suggested an optional additional test with an opaque principal. This is not human peer review or proof of full issue acceptance.
- Issue/branch: #92, `feature/92-order-history`, based on refreshed main `31e4320d003cdd8a6ae019ce74b155564e97d59a`. Local work only; no PR or commit yet.
- Student review status: Implementation understanding and human peer review remain pending. Agent checks are not student approval. Real #79/#80/#84 auth, HTTP denial tests and a fully real purchase-to-history workflow remain outstanding; #92 is not complete.

### Entry 79: Authenticated history endpoint and integration

- Student(s): Thomas Chen (`Tc2006415`), #92 assignee and requester.
- Artifacts: `app/api/routes/order_history.py`, the resolver in `app/services/order_history.py`, router registration in `app/main.py`, `tests/test_order_history_api.py`, README, both setup guides, M2 API/testing/milestone documentation, the temporary working plan (removed during PR review) and this record.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas authorized finishing #92 using the merged authentication foundation and opening a PR. Codex restored the prior service work from the app's saved snapshot, merged main `95c7c8e`, and resolved the provenance append conflict by preserving both histories. It wrote the thin history route, service-layer read authorization adapter, real-auth API and real-store purchase integration tests, and documentation. Authentication remains in the existing shared bearer/session implementation; inactive customers retain history access. No shared customer repository or #93 order-detail code was changed.
- Validation: After integrating main, the required-browser baseline passed 636 tests. Before endpoint implementation, `python -m pytest -q tests/test_order_history_api.py --tb=short` failed 24 tests on the missing route/module/OpenAPI operation. After implementation, `python -m pytest -q tests/test_order_history_api.py tests/test_order_history_service.py tests/test_order_repository.py tests/test_checkout_service.py` passed 80 tests. `python -m compileall app` succeeded; `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed 660 tests with no skips. The committed-data guard, `git status --porcelain --untracked-files=all --ignored -- data/`, `git diff --check`, and 113 local documentation-link checks passed. Commands used this worktree's Python 3.12.10 `.venv/Scripts/python.exe`. An independent read-only agent review found no blocking defects; published-head CI is recorded in the PR.
- Integration limits: Registration, login, cart operations and history run through HTTP; the purchase step calls the real checkout service with real customer/cart/catalog/order stores and a principal resolved from the issued token. The clock is fixed. A fresh history application reopens the same temporary stores. This does not claim #91's checkout HTTP route exists or that #84's entire rollout is complete. Human peer review, student understanding and merge remain pending.
- PR/branch: [PR #120](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120), #92, `feature/92-order-history`; endpoint implementation commit `5fd7962`. [Sreeram's review](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120#pullrequestreview-6002459546) approved `b5b6460`; review of subsequent changes and merge remain pending. No self-approval or merge is authorized.

### Entry 80: Order history review cleanup and main integration

- Student(s): Thomas Chen (`Tc2006415`), #92 assignee and requester; Sreeram Nara (`SreeramNara`) supplied the PR feedback.
- Artifact: Removal of the temporary agent working plan, history entry numbering and references in this record and `docs/milestones/M2.md`, PR description, and documentation conflict resolutions while merging main `aaca156` and `572368d` into `feature/92-order-history`.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas asked Codex to address PR #120 feedback, run tests and push the revision. Codex verified the approving review, removed the working plan, numbered the two existing history disclosures 73 and 74 after main's entries 1–72, and updated their links. It preserved both provenance histories, both setup instructions, and the #92/#94 milestone evidence when resolving conflicts with merged menu availability, JSON helper and staff-provisioning changes, then preserved the shared pricing code and evidence from #121. No new history behavior or test logic was introduced by this cleanup.
- Validation: The focused command `python -m pytest -q tests/test_order_history_api.py tests/test_order_history_service.py tests/test_order_repository.py tests/test_checkout_service.py` passed 80 tests after the merge. `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed 727 tests after integrating `aaca156` and 728 tests after integrating `572368d`, with no skips. `python -m compileall -q app`, 118 local documentation-link checks, sequential provenance numbering, `git diff --check` and `git diff --cached --check` passed. `git status --porcelain --untracked-files=all --ignored -- data/` returned no entries. Commands used this worktree's Python 3.12.10 environment. Test-first new-behavior coverage is not applicable to this documentation cleanup; existing tests verify integration with main.
- PR or commit: [PR #120](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120), addressing [review 6002459546](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120#pullrequestreview-6002459546).
- Student review status: Sreeram approved the previous `b5b6460` revision with non-blocking suggestions. Re-review of this revision, responsible-student understanding and merge remain pending.

### Entry 81: Integrate history with account frontend and order details

- Student(s): Thomas Chen (`Tc2006415`), #92 owner and integration requester; individual understanding remains unconfirmed.
- Artifact: Merges of main `c2d4aa8` and `cf172eb` into `feature/92-order-history`, application router registration, README, API/setup/testing/milestone documentation, this record and PR #120's description.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas requested conflict resolution, tests and a push for re-review. Codex combined the history and detail router registrations, retained the merged account frontend and all main provenance text, combined overlapping documentation, and renumbered the history entries to 74–76 after main's numbered entry 73. A subsequent merge retained the newly merged #87 cart-quantity and #108 staff-sign-in changes, placing the history records at entries 76–79 after main's numbered entries through 75. History and detail implementations and their tests are unchanged. Both setup guides were checked for consistent descriptions of the available endpoints and account UI; no dependency, storage format or business rule changes were introduced.
- Validation: `python -m pytest -q tests/test_order_history_api.py tests/test_order_history_service.py tests/test_order_details.py tests/test_order_repository.py tests/test_checkout_service.py` passed 111 tests. `python -m pytest -q` with `REQUIRE_BROWSER_TESTS=1` passed all 778 tests after `c2d4aa8` and all 803 tests after `cf172eb`, with no skips or warnings. `python -m compileall -q app`, 124 local documentation-link checks, sequential numbered entries and whitespace checks passed. Main's provenance text was verified retained and the history implementation/tests were verified unchanged. `git status --porcelain --untracked-files=all --ignored -- data/` returned no entries. All Python commands used this worktree's Python 3.12.10 environment. Existing regression tests cover this behavior-preserving merge; no new behavior or test logic was authored.
- PR or commit: [PR #120](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120).
- Student review status: The earlier GitHub approval was dismissed. Re-review of this revision, responsible-student understanding and merge remain pending; automated checks do not establish peer approval.

- Review follow-up for [PR #120](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/120#pullrequestreview-6003126115): At Thomas's request, OpenAI Codex merged main `8705f16` to address the integration blocker raised by `gwan-kib`. Codex combined README rows for history and cart removal/clear, preserved main's provenance, moved the four history entries to 77–80, and updated the milestone link and PR verification notes. This work uses the entry's AI-GENERATED label. The history/detail and cart implementations and their regression tests were retained from their respective branches.
- Verification for this merge: 228 focused history, detail and cart tests passed. With Chromium required (`REQUIRE_BROWSER_TESTS=1`), `python -m pytest -q` passed all 862 tests. Compilation, whitespace and provenance numbering checks passed. Git reported no changes under `data/`. Hosted checks and re-review are tracked on the PR.
- Current-main verification: Main advanced to `6bc8e8c` during validation. Codex retained #127's cart regression and provenance, renumbered the history entries 78–81, and updated the milestone and PR links. The same focused suite passed 229 tests. The full Chromium-required suite passed all 863 tests.

### Entry 82: Expose authenticated checkout and receipt replay (#91)

- Student responsible for [issue #91](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/91) is Thomas Chen (`Tc2006415`). Responsible-student review and individual understanding are pending.
- Label is `AI-GENERATED`. OpenAI Codex authored the checkout router, HTTP tests and this entry. It updated app registration, the README, API contract, data model, setup and testing guides, and M2 milestone evidence.
- Codex connected the existing checkout service to the bearer-authenticated HTTP application and wrote tests for its public purchase, failure and retry behavior. The tests exercise real JSON stores, including failed order and cart replacements.
- On Python 3.12, `python -m pytest -q tests/test_checkout_api.py --tb=line` failed all 20 cases before the route existed. After wiring it, `python -m pytest -q tests/test_checkout_api.py --tb=short` passed all 20. With `REQUIRE_BROWSER_TESTS=1`, `python -m pytest -q` passed all 883 tests. `python -m compileall -q app` succeeded and Git reported a clean `data/` directory.
- Branch `feature/91-checkout-http` starts at `da903cc`. Human peer review and integration are pending.

### Entry 83: Customer resource protection evidence for #83 and #84

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #83 and #84.
- Artifact: `tests/test_customer_resource_protection.py` and this record.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Add the end-to-end evidence that kept #83 and #84 open until the checkout route (#91, PR #130) merged.
- Influence: Claude wrote 38 API test cases through real sign-in, cart, checkout and order routes with isolated stores. For #83, a customer signs in, buys once, refills the cart and deactivates. With the old token, profile edits, checkout (with a valid body) and every cart write return 403, repeating deactivation is an allowed no-op, `Customer is inactive` with all stores unchanged; the same account, cart and order remain readable; and a fresh sign-in is still refused at checkout. For #84, all twelve customer-scoped endpoints return 401 with `WWW-Authenticate: Bearer` for missing, invalid and expired tokens, and 403 `Operation not permitted` for restaurant users and administrators, without writes. A second customer cannot read, buy or change the first customer's cart or orders (a foreign order looks exactly like a missing one), and creating his own cart leaves hers unchanged. No application code changed.
- Validation: The behaviour already existed on `main` (`10f0b2f`), so the tests passed when first run; they are characterization and integration evidence, not test-first. With the checkout route temporarily switched to the non-active dependency and the in-lock status check removed, the #83 test failed (an inactive customer's checkout returned 201); the change was reverted. `python -m pytest -q` passed 859 tests and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 62 (run separately to avoid an intermittent local browser hang).
- PR or commit: [PR #131](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/131), branch `feature/83-84-protection-evidence`.
- Review follow-up: Gwantana Kiboigo (`gwan-kib`) noted that the inactive-write list left out `PATCH /customers/me`. Claude added profile edits to the old-token scenario (403 `Customer is inactive`, no writes), checked that repeating deactivation is an allowed no-op, and linked this PR.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 84: Team Receipt M2.3 evidence for #96

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #96.
- Artifact: The "Team Receipt M2.3 evidence for issue #96" section and the responsibility-map link in `docs/milestones/M2.md`, and this record.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Record Sreeram's architectural improvement (#96, PR #116) in the team's M2.3 receipt, following the structure of the existing #98 entry.
- Influence: Claude drafted the section from the merged code, the pre-change source at `95c7c8e`, the PR #113 and #116 reviews, and the recorded test results. It covers the observed weakness, the alternatives considered, the decision, the result and trade-off, and the verification and review evidence.
- Validation: Every link points to the pre-change commit, a merged file or a recorded review. The figures come from the PR #116 record and the merged history: 120 characterization cases, the 5,001-digit regression, and 59 removed and 46 added lines in `app/` (`git diff --numstat 67417bb^1 67417bb -- app`). This is documentation only, so there are no application tests to add; `REQUIRE_BROWSER_TESTS=1 python -m pytest -q` passed unchanged.
- PR or commit: [PR #129](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/129), branch `docs/96-team-receipt`.
- Review follow-up: Thomas Chen (`Tc2006415`) requested changes on PR #129. Claude corrected the baseline: customers and sessions already shared the helper, and there were four atomic-save implementations (shared helper, cart, order, restaurant). It also replaced the initial-commit line counts with the merged figures, said exactly which test edits happened (three monkeypatch targets) while the 120 cases' assertions stayed the same, and linked PR #129.
- Second review follow-up: Thomas Chen (`Tc2006415`) asked for the #107 statement to be narrowed. The receipt now says the staff repository added its own provisioning writes and delegated atomic file replacement to `write_json_array`, rather than claiming no new persistence code.
- Student review status: Sreeram Nara reported on 2026-11-20 that he has read this receipt and that it reflects his understanding of the #96 change. This is his own statement, not an agent check.

### Entry 85: M2 OpenAPI reconciliation (#103)

- Student(s): Gwantana Kiboigo (gwan-kib), issue owner and requester; responsible-student explanation and individual understanding are pending confirmation.
- Artifact: tests/test_m2_openapi_contract.py, tests/test_openapi.py, app/api/openapi.py, docs/M2_API_CONTRACT.md, docs/examples/m2.json, docs/milestones/M2.md, and this record.
- Label: AI-GENERATED.
- AI tool: ChatGPT (OpenAI).
- Purpose: Audit and reconcile M2 generated OpenAPI descriptions, parameters, security, request/response models, statuses, examples and M1 compatibility without changing feature business logic.
- Influence: ChatGPT reviewed the actual route/model source, authored a 23-operation API documentation/response audit and its TestClient tests, added the opaque-ID cart-item deletion to the existing selective OpenAPI 422 exclusion, corrected an outdated example-bundle status claim, and linked the evidence in the M2 contract and checkpoint. No service, repository, data format or actual endpoint behavior changed.
- Validation: Static source/contract comparison and relative documentation-link checks (no unresolved local links) were completed. [Hosted PR #134 CI run 44877204814](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877204814) on a90f821 passed python -m compileall app, the required-browser python -m pytest suite (929 tests in 31.77s, no failures or skips), and the committed-data guard. This is actual hosted verification; the agent did not run Python locally. No live Canvas source recheck, teammate review, or student-run verification is asserted here.
- PR or commit: [Issue #103](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/103), [PR #134](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/134), branch docs/103-m2-openapi-audit.
- Student review status: Pending human review and Gwantana's confirmation of understanding; agent-authored verification cannot establish these.

### Entry 86: Customer cart and checkout frontend (#100)

- Student(s): Gwantana Kiboigo (`gwan-kib`), assigned to [issue #100](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/100). Responsible-student walkthrough and understanding confirmation are pending.
- Artifact: `frontend/customer-session.js`, `frontend/cart.html`, `frontend/cart.js`, updates to `frontend/app.js`, `frontend/index.html`, `frontend/account.html`, `frontend/styles.css`, `tests/browser/test_cart_checkout_browser.py`, README, both setup guides, and the testing guide.
- Label: `AI-GENERATED`
- AI tool: OpenAI ChatGPT (GPT-6).
- Purpose: Implement the frontend customer-to-order feature using the already integrated M2 authentication, cart, checkout, order APIs, team conventions, and source contract.
- Influence: AI wrote the new customer cart UI, REST integration, menu add actions, browser tests and supporting documentation. It kept business rules server-side; a saved order is displayed from the checkout response or owned order history. A lost checkout response triggers read-only receipt reconciliation and permits only explicit replay of the original cart ID/revision.
- Validation: The contract, live API routing, source and tests were inspected through the connected GitHub repository. Browser tests were committed before implementation, but local pytest/Chromium could not run through the connector. Initial GitHub Actions detected a Playwright locator ambiguity (1 failed, 926 passed), which was corrected. The customer-switch regression then failed before its app fix ([run 44877401379](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877401379): 1 failed, 930 passed) and passed afterward ([run 44877414386](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877414386): 931 passed). The complete final implementation with the explicit pending-reset replay regression passed [run 44877477188](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877477188): Python 3.12, `python -m compileall app`, `REQUIRE_BROWSER_TESTS=1 python -m pytest` (932 passed), and the CI committed-data guard. These verify the code revision `4c221b0`; the provenance-only update itself does not change app behavior. Responsible-student demonstration/understanding confirmation and independent teammate review remain pending.
- Review follow-up (2026-11-21): Thomas Chen (`Tc2006415`) requested three changes in [PR #133](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/133): look up a persisted receipt even when cart GET fails, reload the actual cart after a 409 stale revision, and display quantities above JavaScript's safe-integer range without rounding. ChatGPT added regression cases before each production correction, then changed cart reconciliation and made the customer REST transport preserve numeric JSON quantity fields as exact display strings. Sreeram's non-blocking suggestion to use general rather than quantity-specific 422 errors outside quantity writes was also adopted. Main now contains entry 84 from merged PR #129, so the #100 entry was renumbered to 86 after merging PRs #129 and #134. Automated verification of these review revisions is pending CI; do not infer student approval or understanding from these changes.
- PR: [#133](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/133).
- Student review status: Pending; neither agent changes nor automated checks establish student understanding or peer review.

### Entry 87: Cross-subsystem persistence verification (#95)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #95 coordinator and requester; personal review and understanding are not inferred from automated checks.
- Artifact: `tests/test_cross_subsystem_persistence.py`, `docs/CROSS_SUBSYSTEM_VERIFICATION.md`, the issue #95 milestone evidence in `docs/milestones/M2.md`, and this provenance entry.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT (OpenAI GPT-6).
- Purpose and influence: Generated a consolidated cross-subsystem test suite and a traceability matrix for stable customer/restaurant/menu/cart/order identifiers, owner boundaries, fresh-instance persistence, malformed and unreadable stores, validation-before-write and checkout's saved-order/failed-cart-reset policy. Reused the existing implementation and isolated storage fixtures rather than duplicating subsystem repositories.
- Validation: Inspected the source, API contracts, owner tests and repository boundaries. In [GitHub Actions diagnostic run 44877528951](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877528951), `python -m pytest -q tests/test_cross_subsystem_persistence.py` passed **22 tests** in 0.63s. With `REQUIRE_BROWSER_TESTS=1`, `timeout --signal=INT 120s python -m pytest -vv --tb=short` passed **943 tests** in 27.85s. `python -m compileall app` and the committed-data guard completed successfully. An earlier focused diagnostic failed one test because the test patched `Path.read_bytes` while the restaurant repository uses `Path.read_text`; the injection was corrected and all 22 tests then passed. The temporary CI diagnostics were restored to the normal workflow on the branch; the final ordinary CI rerun is separately tracked on the PR. No local Python run, student walkthrough or teammate review is claimed.
- PR or commit: [PR #132](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/132), branch `feature/95-cross-subsystem-verification`. Refs #95 without an auto-close keyword.
- Student review status: Pending responsible-student walkthrough and teammate review. No review, merge or acceptance is asserted.

### Entry 88: Cross-subsystem error-precedence characterization (#102)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #102 assignee. Student verification and understanding are pending.
- Artifact: `tests/test_cross_subsystem_error_precedence.py`, `docs/milestones/M2.md`, and this record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT (OpenAI).
- Purpose: Cover error-precedence and persistence-invariance gaps across authenticated customer, cart, checkout and restaurant-management HTTP operations after PR #110 was merged.
- Influence: ChatGPT authored a parameterized HTTP characterization suite using the existing authentication fixtures and per-test JSON stores. It verifies that unauthorized and wrong-role calls receive 401/403 ahead of model-validation errors, that authorized calls with the same structurally invalid body receive 422, and that inactive customer writes are denied. Each rejection asserts unchanged bytes for all six initialized test stores. The snapshot helper can represent missing files but this fixture initializes all six. No application code was changed.
- Validation: Original [hosted CI run 44877788690](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877788690) on PR head `1339a64` passed compilation, required-browser pytest (930 tests) and the `data/` guard. This preceded the recent main merges. The previous sync to main queued CI; the merge after #132 must pass required-browser CI before merging. Sreeram independently tested 9 focused cases and 953 tests split into backend and Chromium runs on the prior head and approved the intended behavior; this is not a CI result for the new head. This is characterization of intended behavior, not a failing-before production defect. Original defect evidence remains in entries 55–57 for PR #110.
- PR: [#135](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/135), branch `test/102-cross-subsystem-error-precedence`.
- Student review status: Sreeram approved the previous head's test behavior with only a merge/sync blocker; the current post-#132 head needs CI and a final review-validity check. Responsible-student walkthrough is pending.

### Entry 89: M2 handoff documentation audit and #104 backlog coordination

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue coordinator and requesting student; responsible-student review is pending.
- Artifact: [Issue #104](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/104), `README.md`, `docs/FIRST_TIME_SETUP.md`, `docs/DATA_MODEL.md`, `docs/milestones/M2.md`, `docs/AUTH_DESIGN.md`, `docs/M2_API_CONTRACT.md`, `docs/TESTING.md`, and this provenance entry.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Translate the M2 integration/release backlog into an evidence-based documentation audit, correct stale setup/status text, including matching `httpx2` to the pinned dependency after Sreeram's review, and build a source-to-issue/test/PR handoff checklist.
- Influence: AI authored substantial changes to the cited documentation, the M2 handoff matrix and release/demo checks; issue #104 itself records AI-GENERATED backlog planning. No student-authored review or agreement is inferred.
- Validation: Inspected the repository's `main` tree, relevant documentation, issue #104 and merged/open PR metadata on 2026-11-20 and rechecked against merged PRs #132–#135 and #138 on 2026-11-21; checked that pending integration work was not represented as delivered. The reconciled branch was checked across **27 Markdown files and 347 relative repository-path links**, with no missing repository targets. External URLs and fragment anchors were not verified. Documentation-only changes; no application tests or manual demo were run. Student review and integrated-release checks remain separate gates.
- PR or commit: [PR #137](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/137), branch `docs/104-m2-handoff-audit`; [issue #104](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/104).
- Student review status: Pending. Gwantana must review/validate the final documentation and confirm understanding; Sreeram's requested change was applied; re-review is pending.

### Entry 90: Complete customer-to-order workflow integration evidence (#101)

- Student(s): Gwantana Kiboigo (`gwan-kib`), responsible for issue #101; student walkthrough and understanding remain unconfirmed.
- Artifact: `tests/test_complete_workflow.py`, `tests/browser/test_complete_workflow_browser.py`, `docs/TESTING.md`, and `docs/milestones/M2.md`.
- Label: `AI-GENERATED`.
- AI tool: OpenAI ChatGPT (GPT-6).
- Purpose: Add integrated verification of the actual customer journey, customer/restaurant/cart/order boundaries, checkout failure recovery and visible browser receipt.
- Influence: ChatGPT authored the HTTP and Chromium tests, assertions, rule matrix, documentation and this provenance entry. Production business rules and repositories were not changed. The browser tests originally depended on #100's frontend branch; PR #133 has since merged into main.
- Validation: Original stacked PR #136 revision ec2e271 passed hosted required-browser CI ([run 44877877769](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/44877877769)). On reviewed head `2a6bce4`, Thomas's Codex-assisted technical review reported 12 focused tests passing and 978 tests passing with required Chromium, plus successful compilation and clean `data/` guard. That revision preceded the merge of #102/#104 into main and the navigational test improvement; the resolved head needs new CI verification. No local tests were run by this assistant. Human reviewer sign-off and responsible-student walkthrough remain pending. #95 persistence verification PR #132 has merged.
- PR or commit: [Issue #101](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/101); feature branch `feature/101-complete-workflow-tests`. [PR #136](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/136).
- Student review status: Pending. Automated results and agent checks do not establish independent human review or individual understanding.

### Entry 91: M2 Scrum meeting record and handoff (#104)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #104 coordinator and requesting student.
- Artifact: `scrum/M2-SCRUM-MEETING-2026-11-05.md` and its link in `docs/milestones/M2.md`.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Preserve the documented November 5 Scrum meeting and give the M2 handoff a traceable record.
- Influence: ChatGPT drafted the Markdown record and added the milestone link. The notes distinguish the same-day update from later pull-request evidence. Attendance, decisions and actions missing from the original record are left for team confirmation.
- Validation: Compared the notes with the November 5 and November 21 comments on issue #104 and the linked GitHub merge records. Checked the local documentation targets. The change is documentation only.
- PR or commit: [Issue #104](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/104), branch `docs/104-m2-scrum-notes`.
- Student review status: Pending.

### Entry 92: Food4Thought frontend redesign (#140)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue #140 assignee and requesting student.
- Artifact: Frontend HTML, CSS, JavaScript, decorative food photography and icons, browser regressions, setup and testing documentation, and this entry.
- Label: `AI-GENERATED`.
- AI tools: OpenAI Codex and OpenAI ImageGen.
- Purpose: Give the existing customer and staff flows a consistent green design and make menu availability changes discoverable only in restaurant management.
- Influence: Codex implemented the shared styles, responsive layouts, feedback and staff controls with the existing frontend modules and REST client. The sign-in role is used for presentation. The existing backend role and restaurant assignment checks remain authoritative. ImageGen produced decorative photos for the hero, representative dishes and fallback imagery. Codex authored the browser test updates.
- Validation: The test-only commit was added before the implementation. The [focused baseline run](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/45518049034) reproduced the signed-out defect: two availability buttons rendered when the test expected zero. The [implementation CI run](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/45517607903) passed 991 tests with required Chromium and passed the committed-data guard. The [browser capture run](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/45517676214) captured desktop discovery and staff pages and mobile menu and cart pages with isolated data. Local repository/service regression tests passed 58 cases; local Chromium setup stalled because Windows denied loopback connections.
- PR: [#142](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/142). [Issue #140](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/140).
- Student review status: Pending responsible-student walkthrough and peer review.

### Entry 93: Food4Thought logo, illustrations and spacing (#140)

- Student(s): Gwantana Kiboigo (gwan-kib), issue assignee and requesting student.
- Artifact: Frontend templates, shared styles and presentation helpers, logo, illustration assets, Material Symbols sprite and two existing Chromium tests.
- Label: AI-GENERATED.
- AI tool: OpenAI Codex.
- Purpose: Apply a Food4Thought logo, Google Material Symbols, restaurant-specific SVG illustrations and consistent spacing to the redesign.
- Influence: Codex drew the original brand mark and illustrations, assembled the sprite from the upstream Material Symbols Outlined SVGs and updated the templates and styles. Restaurant illustrations attach to stable IDs, and the default storefront symbol covers other restaurants. Browser actions and accessibility labels keep their original meaning. Two browser tests compare the number of images before and after submitting user text so the brand mark can coexist with the existing checks for injected images.
- Validation: Checked JavaScript syntax, four SVG files, the shared logo on all six pages, and references to the Material Symbols and restaurant illustrations. The 120 focused repository and service tests passed. The local Windows environment blocked loopback during Uvicorn startup, so Chromium verification is tracked on PR #142.
- PR: [#142](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/142).
- Student review status: Pending.

### Entry 94: Local demo accounts and sign-in presets (#141)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue assignee and requesting student.
- Artifact: Local demo launcher, customer sign-in template and JavaScript, shared styles, setup guides, and tests.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose: Make the customer, Cedar Bowl manager, and administrator accounts easy to reuse during demonstrations.
- Influence: Codex wrote the launcher, reused the existing registration and staff provisioning services, added form presets, and routed each authenticated account to its matching page. Demo data and generated preset passwords live in the ignored demo directory.
- Validation: All 911 non-browser pytest tests passed using an in-process event loop adapted to the Windows execution environment. Repeated setup preserved existing data, and all three roles signed in after recreating the app. A JavaScript smoke test with a simulated DOM verified prefill and role destinations. The Chromium click-through awaits a browser-accessible local server.
- Issue: [#141](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/141).
- Student review status: Pending.

### Entry 95: M3 workflow, API, and persistence contract (#148)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue assignee and requesting student.
- Artifact: [M3 workflow contract](milestone3/M3_WORKFLOW_CONTRACT.md) and this entry.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose: Give the M3 implementation teams a common workflow, API, and persistence proposal.
- Influence: Codex reconciled the M3 instructions, project specification, interactive mockup, and current M2 implementation. It drafted the state matrix, example payloads, report rules, and single-file fulfillment proposal. The document identifies decisions that require team approval.
- Validation: Reviewed the restaurant workflow and administrator reports in the course mockup. Parsed 14 JSON examples and checked the order/delivery IDs and states, example monetary totals, 15 linked issues, and six repository paths on `e1de8d8e`. Documentation-only change.
- Commit: [`82a4bec3`](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/82a4bec3e2af971f20dfa3c7b0936af07bee0992). [Issue #148](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/148).
- Student review status: Pending responsible-student walkthrough and teammate sign-off.

### Entry 96: M3 workflow contract review follow-up (#148, PR #171)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: [M3 workflow contract](milestone3/M3_WORKFLOW_CONTRACT.md) and this entry.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address the three inline review comments on PR #171.
- Influence: Drafted owner-scoped cancellation, receipt-first checkout replay, and nullable saved driver display name; expanded implementation verification scenarios. Active-customer-only cancellation and route naming are proposed for team sign-off.
- Validation: Compared the replay sequence against the existing CheckoutService and M2 API contract, checked the revised contract against the three review comments, parsed 15 JSON examples and checked matching order/delivery identifiers, states, driver name and monetary total. Documentation only; no runtime tests executed for this follow-up. Mockup details rely on the reviewer's recorded observations.
- PR: [#171](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/171).
- Student review status: Pending responsible-student walkthrough and teammate sign-off.

### Entry 97: M3 contract second review follow-up (#148, PR #171)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: [M3 workflow contract](milestone3/M3_WORKFLOW_CONTRACT.md) and this entry.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address the two remaining review comments on PR #171.
- Influence: Clarified that restaurant fulfillment requires a current restaurant assignment, whereas administrator reports require only the administrator role. Made parent restaurant existence and ID validation explicit for new purchases, not receipt replays, and added corresponding implementation verification cases.
- Validation: Compared the revised wording with the existing AUTH_DESIGN role model and CheckoutService at `0ec5f2b`, checked both review comments, and parsed all 15 JSON examples to guard against documentation regressions. Documentation only; no runtime tests executed.
- PR: [#171](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/171).
- Student review status: Pending responsible-student walkthrough and teammate sign-off.

### Entry 98: Role-aware sign-in and navigation (#168)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student and issue assignee.
- Artifact: Staff and customer session/navigation modules, login response metadata, regression tests, and related documentation.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose: Keep each account in the right workspace when signing in, browsing public menus, or switching roles.
- Influence: Codex implemented shared workspace routing, staff navigation and tab sign-out, role and assignment visibility, and role-switch and authorization regressions.
- Validation: The [baseline Chromium run](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/46490596107) reproduced five failures, with 996 other tests passing. The implementation checks are tracked in the PR.
- PR: [#172](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/172).
- Student review status: Pending student walkthrough and peer review.

### Entry 99: Account-selection review follow-up (#168, PR #172)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: Session navigation, shared account form, staff sign-in link, browser regressions and README.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address the two account-selection review findings.
- Influence: Clear both legacy sessions before any role-specific navigation if their order is unknown; allow explicit customer account switching while preserving the existing session until successful sign-in. Expanded the browser regression to use distinct customers and added legacy-session cases. Reconciled provenance entries with main without discarding earlier records.
- Validation: Reviewed the affected session modules and both review findings; added browser regression scenarios for legacy dual tokens, rejected credentials and successful account replacement. Runtime verification is tracked in the PR's CI; student walkthrough and peer review remain pending.
- PR: [#172](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/172).
- Student review status: Pending.

### Entry 100: Restaurant name search (#158)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #158.
- Artifact: `GET /restaurants` name query (`app/api/routes/restaurants.py`, `app/services/restaurant.py`), the discovery page's name box (`frontend/index.html`, `frontend/app.js`, `frontend/styles.css`), `tests/test_restaurant_search.py`, a browser regression in `tests/browser/test_frontend_browser.py`, two adjusted existing tests, README and an M1 contract note.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Add restaurant name search alongside the existing cuisine filter, as the final project requirement asks.
- Influence: Claude chose the matching rule (case-insensitive `casefold()` containment on the name, whole-value cuisine unchanged, both must match, blank values 422 before storage is read), implemented it in the service and route, added the UI box and status text, and wrote the tests. The existing unknown-parameter test used `name` as its example, so it now uses `sort`; the OpenAPI audit now expects `name` and `cuisine` on `GET /restaurants`.
- Validation: The new API tests (14 of 17) and the browser test failed before the change and pass after it. Discovery browser tests, including the 390 px layout check, pass. A desktop screenshot was checked after widening the search row so the cuisine placeholder is not clipped. `python -m pytest -q --ignore=tests/browser` passed 928 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 94.
- PR or commit: [PR #173](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/173), branch `feature/158-restaurant-name-search`.
- Student review status: Sreeram Nara reported on 2026-12-01 that he has read this code and can explain it. This is his own statement, not an agent check.
### Entry 101: Administrator reports from saved orders (#156)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #156.
- Artifact: `app/services/reports.py`, `app/schemas/report.py`, `app/api/routes/reports.py`, `OrderRepository.list_orders`, the M3 status set in `app/schemas/order.py`, `tests/test_reports.py`, OpenAPI audit updates in `tests/test_m2_openapi_contract.py`, and the README endpoint table.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Implement the three read-only administrator reports defined in the M3 workflow contract.
- Influence: Claude implemented the contract's report rules: delivered-only revenue summed in cents per restaurant; item quantities across all statuses grouped by restaurant and item ID; status counts in lifecycle order with zeros; legacy `placed` read as `pending`; ties broken by stable IDs; labels taken from the last contributing snapshot; no catalog joins and no writes. To let saved orders hold the contract's statuses, it widened `Order.status` to the M3 set (plus legacy `placed`) and added `normalized_status`, without changing how checkout saves orders or how statuses change, which remain #150/#151.
- Validation: `tests/test_reports.py` (24 cases) failed at collection before the change and passes after it. It covers mixed statuses across two restaurants, ties, renamed snapshots, live catalog edits, a newly delivered order, empty data, no writes, 401/403 for anonymous, expired, customer and restaurant-user callers, and 500 for corrupt, missing or unknown-status data. The OpenAPI audit now lists the report routes and the widened status enum. `python -m pytest -q --ignore=tests/browser` passed 935 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 93.
- PR or commit: [PR #174](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/174), branch `feature/156-reports`.
- Student review status: Sreeram Nara reported on 2026-12-01 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #174, 2026-12-02, Claude): added a store with a nonzero count for every lifecycle state (including Confirmed and Ready, and `pending` beside legacy `placed`) and a counting repository proving each report reads the order store exactly once. Test-only change; `tests/test_reports.py` passes 27. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 102: My Orders page with active and past orders (#154)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #154.
- Artifact: `frontend/orders.html`, `frontend/orders.js`, the **My orders** navigation link (`index.html`, `account.html`, `cart.html`, `session-navigation.js`), the **View order** link on checkout (`cart.html`, `cart.js`), styles, `tests/browser/test_my_orders_browser.py` and the README.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Let customers follow their orders and reopen old receipts, using the existing customer order API.
- Influence: Claude designed and built the page. It splits orders into Active (Pending through Out for delivery) and Past (Delivered, Cancelled) using the M3 contract's customer labels, with legacy `placed` shown as Pending. It shows receipts from the saved snapshot, shows the saved driver display name only when the API supplies `driver_name`, handles signed-out, empty, 401, 404, 500 and network-failure states, and links checkout confirmation to the saved order. Customer cancellation controls are not included because the cancellation API (#151) does not exist yet.
- Validation: The six browser tests failed before the page existed and pass after it. They cover checkout → View order → My Orders, all eight statuses with another customer's order hidden, status refresh after staff progress, mocked delivery fields, empty and inactive-customer history, and signed-out, missing-order, 500 and 401 states. A desktop screenshot and a 390 px width check were reviewed. `python -m pytest -q --ignore=tests/browser` passed 935 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 99.
- PR or commit: [PR #175](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/175), branch `feature/154-my-orders` (built on `feature/156-reports` for the M3 statuses).
- Student review status: Sreeram Nara reported on 2026-12-01 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #175, 2026-12-02, Claude): the receipt now shows the customer-facing delivery stage from `delivery_status` (Waiting for a driver, Driver assigned, On the way, Delivered) beside the saved driver name. New browser tests cover genuine `pending` beside legacy `placed`, another customer's receipt opened by URL, a network failure recovered by Refresh orders, and each delivery stage (mocked until #152/#153). The four delivery-stage cases failed before the change; the file passes 14. Cancellation controls wait for the #151 API and are tracked on #154. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.

- Merge reconciliation (PR #175; ChatGPT, `AI-GENERATED`; requested by Gwantana Kiboigo): combined My Orders and administrator Reports navigation, CSS, README rows and provenance entries when integrating main. Validation: compared both versions against their common ancestor; combined CI and student review pending.

### Entry 103: Administrator reports page (#157)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #157.
- Artifact: `frontend/reports.html`, `frontend/reports.js`, the administrator **Reports** header link in `frontend/session-navigation.js`, report table styles, `tests/browser/test_admin_reports_browser.py` and the README.
- Label: `AI-GENERATED`
- AI tool: Claude (Anthropic), via claude.ai.
- Purpose: Show the three #156 reports to administrators in the deployed app.
- Influence: Claude built a read-only page that loads each report separately, so one failure does not hide the others. It states the delivered-only and all-statuses scopes in the headings, shows the historical labels returned by the API, keeps quantities exact, and lets 401/403 from the API decide access, shown once for the page. It handles loading, empty, signed-out, 500 and network-failure states, and adds a Reports link for administrators next to their existing Create restaurant workspace.
- Validation: The six browser tests failed before the page existed and pass after it. They cover all three tables with historical labels and no writes, a newly delivered order after refresh, empty data with the navigation link and the existing workspace, a restaurant manager refused by the backend, a signed-out visitor with no requests, and per-report 500 plus page-wide 401. A desktop screenshot and a 390 px width check were reviewed. `python -m pytest -q --ignore=tests/browser` passed 935 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 99.
- PR or commit: [PR #176](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/176), branch `feature/157-admin-reports-page` (built on `feature/156-reports`).
- Student review status: Sreeram Nara reported on 2026-12-01 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #176, 2026-12-02, Claude): each report now renders as soon as its own response arrives, and a successful response that is not an array of well-formed rows shows a report-specific error without stopping the others. Item and restaurant names in the item ranking show their stable IDs underneath. Three new browser tests (8 cases: six unreadable bodies, a held slow report, and matching names) failed before the change and pass after; the file passes 14. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.

### Entry 108: Sign-in-first entry (#170, PR #177)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student and issue assignee.
- Artifact: Default frontend routing, shared sign-in initialization and navigation links, session-check API and service/model, HTTP/OpenAPI and browser regression tests, setup and authentication documentation.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Open Food4Thought to sign-in by default while preserving role workspaces and public deep links.
- Influence: Implemented the entry using the existing shared account page, separated explicit browsing from launch, reused the role-navigation implementation and added a read-only bearer session check to restore staff sessions using current assignments.
- Validation: Inspected the merged #168 implementation and wrote regression tests before implementation. Hosted CI results are tracked on the PR; local runtime and packaged Compose checks were not run in this environment. Docker packaging is pending #161/#162.
- PR: [#177](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/177).
- Student review status: Pending responsible-student walkthrough and peer review.

### Entry 109: Sign-in-first review follow-up (#170, PR #177)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: Account initialization, session service comment, browser regression tests, and provenance.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address stale session responses, service clarity, and duplicate provenance numbering.
- Influence: Ignore stale staff session responses and continue to the normal forms/profile path; cover token removal and replacement during success, rejection and network failure; reconcile with main's reports changes.
- Validation: Reviewed the session helpers and merged report changes; hosted CI is required for runtime verification. Docker integration is tracked in PR #178.
- PR: [#177](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/177).
- Student review status: Pending student walkthrough and peer review.

- Review follow-up (PR #177, 2026-12-03, ChatGPT, AI-GENERATED): Addressed the two navigation regressions reported by Thomas Chen. Artifacts: `frontend/account.js`, `frontend/staff-session.js`, and `tests/browser/test_entry_browser.py`. Added an entry-page hashchange handler and reused legacy forwarding after a pending staff-session check; automatic restoration replaces the redirecting history entry, while explicit sign-ins retain ordinary navigation. Added a same-tab bookmark regression and Back-navigation regressions for managers and administrators. Validation: inspected the existing entry/navigation code and reviewer reproductions; new runtime verification is tracked by hosted CI. Student walkthrough and peer review remain pending.

### Historical order receipts (#150)

- Responsible student: Thomas (`@Tc2006415`), issue owner.
- Artifacts: order and checkout schemas, checkout service, three customer receipt routes, cart and My Orders status labels, receipt and OpenAPI tests, browser checkout test, and order data model and M2 contract notes.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas approved the scope and requested a PR. Codex authored the implementation, tests and documentation. New checkout saves Pending. Customer responses translate the legacy status while preserving the purchase fields and the stored legacy record.
- Validation: Four HTTP cases first failed on the old status. A Chromium test then exposed the cart's hidden status badge. Targeted tests verified both fixes. The full local suite with Chromium required passed 1,080 tests with two Playwright cleanup warnings on the final run. Stored terminal examples cover retrieval. The real cancellation, delivery-completion and permanent-deactivation checks belong to #151, #153 and #159.
- Code and review: [Implementation commit](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/0dfa6f8796f4c185b92f8cf95646b01e7309e215) for [#150](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/150). A separate Codex review checked the changes and identified the fixture and response-model overlap with [PR #179](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/179).
- Review follow-up: [Sreeram's approval on PR #183](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/183#pullrequestreview-6181112799) records the peer review. Codex resolved the provenance conflict by retaining both #177 entries and the #150 entry.
- Thomas completed the walkthrough on 2026-12-04. He explained that the delivered receipt keeps the original dish name, $26.74 total, and checkout address. A new order for the same two bowls uses the new name, $40 total, and updated address. `replace_order` compares the purchase fields with the saved order and rejects changes to those fields. [Walkthrough on issue #150](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/150#issuecomment-7432316734)

### Restaurant order management and customer cancellation (#151)

- Responsible student: Thomas (`@Tc2006415`), issue owner.
- Artifacts: order management routes and service, restaurant assignment check, receipt projection, order repository, generated OpenAPI, data model notes and `tests/test_order_management.py`.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: Thomas confirmed the shared `replace_order(order)` signature and authorized the PR. Codex wrote the implementation, tests and documentation against the approved #148 matrix and #150 snapshot model.
- Validation: The first 25 cases failed against the missing routes and repository method. Independent Codex review identified the shared receipt projection needed for #179 and a timing-dependent inactive-customer error. Both follow-up tests failed before their changes. All 27 focused tests passed, including a real checkout and cancellation with comparison of every purchase field after a fresh repository read. The full Chromium-required suite passed all 1,135 tests.
- Code and review: [Issue #151](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/151), branch `feature/151-restaurant-orders`. [Peer review on PR #185](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/185#pullrequestreview-6196087087).
- Thomas completed the walkthrough on 2026-12-04. He explained that a customer who still sees Confirmed receives `409 Conflict` if the kitchen has already saved Preparing. The backend reads the saved status under the workflow lock, and cancellation is allowed only while the order is Pending or Confirmed.

### Entry 104: Delivery creation and driver assignment (#152)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #152.
- Artifact: `app/services/delivery.py`, `app/api/routes/deliveries.py`, `app/repositories/driver.py`, `data/drivers.json`, the nested `Delivery`, `OrderView`, `DeliveryView` and `AssignDriverRequest` models and the `CheckoutReceipt`/`CheckoutResponse` split in `app/schemas/order.py`, `OrderRepository.replace_order`, the `DRIVERS_DATA_PATH` setting, the customer order routes' `OrderView` responses, `tests/test_deliveries.py`, `tests/contracts/order_view.py`, updated order/checkout/report/OpenAPI tests, and README, DATA_MODEL, FIRST_TIME_SETUP and M2 contract notes.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Let the assigned restaurant user create one delivery for a Ready order, assign a roster driver and read the delivery, following the M3 workflow contract.
- Influence: Claude implemented the contract's embedded-delivery design: the delivery is stored inside its order, every change is one atomic replacement of the order store under the shared workflow lock, the driver's name is copied at assignment, repeats return the saved result without writing, and contradictory order/delivery pairs are rejected as corrupt data. Customer order responses became `OrderView` (snapshot plus `delivery_status` and `driver_name`) so driver IDs and the delivery record stay staff-only. Order status transitions, the restaurant order queue and pickup/completion remain with #151/#153.
- Validation: `tests/test_deliveries.py` (55 cases) failed before the implementation (55 failed) and passes after. It covers the roster, creation, repeats, non-Ready states, missing and other-restaurant orders, driver assignment, replacement conflicts, unknown drivers, invalid bodies, a roster rename, the customer view, 401/403 for every route, a removed assignment, reload, a failed replacement and contradictory stored records. Existing order, checkout, report and OpenAPI tests were updated for the `OrderView` fields. `python -m pytest -q --ignore=tests/browser` passed 993 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 93.
- PR or commit: Branch `feature/152-deliveries` (built on `feature/156-reports` for the M3 statuses).
- Student review status: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #179, 2026-12-03, Claude): merged `main` (#174–#176) and Thomas's #150 branch (PR #183), and adopted its `PurchaseSnapshot` / `OrderView` / `CheckoutReceipt` design instead of a second copy. `OrderView` keeps #150's `placed` → `pending` read normalization and adds `delivery_status` / `driver_name`. Updated #150's legacy-receipt test, and the Reports and My Orders browser fixtures, so saved Picked Up/Delivered orders carry their matching delivery. `python -m pytest -q --ignore=tests/browser` passed 1013 and `REQUIRE_BROWSER_TESTS=1 python -m pytest -q tests/browser` passed 122. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Integration follow-up (2026-12-04, Claude): merged `main` with #185 (#151). There is one `replace_order`: #185's purchase-field check plus the full `Order` validation, which also enforces that order and delivery states agree. Removed the second `OrderView.of` that git auto-merged into `AssignDriverRequest`, keeping the delivery-aware version. #185's fixtures give Picked Up/Delivered orders their delivery and expect the view's delivery fields. A new test takes a real checkout through confirm → preparing → ready with the #185 staff API, creates the delivery and assigns a driver, then checks that the staff and customer views match and that a Ready order can't be cancelled. `python -m pytest -q --ignore=tests/browser` passed 1046. Student review of this follow-up: pending.


### Entry 105: M3 demonstration data (#162)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #162.
- Artifact: the demo-order seeding in `app/scripts/run_demo.py`, `tests/test_demo_data.py`, `docs/milestone3/DEMO_DATA.md`, and the demo notes in FIRST_TIME_SETUP and QUICK_SETUP.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Give a fresh demo (local or Docker) the starting data the five M3 scenarios need, with a documented reset.
- Influence: Claude added six seeded orders for the demo customer, covering Delivered (with an older price and address), Cancelled, a second restaurant, Picked Up, Ready and Pending. They are saved through the normal order repository only when the demo directory has no order store yet. Claude also wrote the data and scenario guide. It builds on the #141 demo accounts and the #152 roster; packaging the roster into the Docker image depends on #161.
- Validation: `tests/test_demo_data.py` (6 cases): the four seeding tests failed before the change and all pass after. `python -m pytest -q --ignore=tests/browser` passed 1016. No Docker run was possible in this environment.
- PR or commit: Branch `feature/162-demo-data` (built on `feature/152-deliveries`).
- Student review status: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #180, 2026-12-03, Claude): `orders.json` is now created only after the six seed orders are built and validated, in one atomic write, so a failed or interrupted first start leaves no store and the next start seeds again. Two new tests (a failed account setup, and a failed order write) failed before the change and pass after. DEMO_DATA.md now gives the full checkout → confirm → preparing → ready → delivery → driver → pickup → delivered → reports sequence, and says that Swagger can only replace a missing screen, never a missing endpoint. `python -m pytest -q --ignore=tests/browser` passed 1021. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.


### Entry 106: Authorization audit across the M3 API (#160)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #160.
- Artifact: `tests/test_authorization_matrix.py` and the M3 rows and audit note in `docs/AUTH_DESIGN.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Check every API operation against the agreed role and ownership matrix with direct requests, and keep that check complete as routes are added.
- Influence: Claude encoded the access matrix as data, checked it against the live OpenAPI inventory, and generated direct-request checks for anonymous, invalid and expired tokens, each role, inactive customers, unassigned restaurants and removed assignments. All of them verify that a refused request changes no store.
- Validation: `tests/test_authorization_matrix.py` passes 126 cases. No authorization gap was found, so no defect issue was opened. To confirm the audit can fail, removing the restaurant-assignment check from `DeliveryService` temporarily made 8 cases fail; the change was reverted.
- PR or commit: Branch `feature/160-authorization-audit` (built on `feature/152-deliveries`).
- Student review status: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Review follow-up (PR #181, 2026-12-03, Claude): every allowed call now runs against state where it can succeed: a cart, a cart line, a cart ready to check out, a delivery, valid sign-in details. Each asserts the documented success status and a meaningful body, so a 404/409/422/500 no longer counts as access. Inactive-customer reads and the repeated deactivation must now succeed with no store changes. Every no-change check includes the driver roster. Wrong-credential sign-in is a separate test. The PR now refs #160 rather than closing it, until the #151/#153/#177 routes are added. `tests/test_authorization_matrix.py` passes 127. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Integration follow-up (2026-12-03, Claude): after #177 merged, added `GET /auth/session` to the matrix as "any signed-in role", with checks that each role reads only its own session and nothing is written. `tests/test_authorization_matrix.py` passes 131. Student review of this follow-up: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.
- Integration follow-up (2026-12-04, Claude): after #185 merged, the inventory check failed, as designed, because the four #151 operations were missing. They are now in `MATRIX` and `SUCCESS`. Staff move a Preparing order to Ready, and the customer cancels a Pending order, both as real transitions. Unassigned restaurants, other roles and inactive customers are refused with no store changes. `tests/test_authorization_matrix.py` passes 154. Student review of this follow-up: pending.

- Merge integration (PR #180, 2026-12-04, ChatGPT): reconciled the concurrent additions to docs/PROVENANCE.md, retaining both entries 105 and 106. No application logic changed during conflict resolution. Verified both source additions were preserved; student review pending.

### Entry 110: Stop hung CI test runs early with a stack dump

- Student(s): Sreeram Nara (`SreeramNara`).
- Artifact: the test step in `.github/workflows/ci.yml` and the CI note in `docs/TESTING.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Several CI runs (#174, #176, #180 on 2026-12-02/03) hung for hours at the start of the first non-browser test file, right after the browser tests. The hang never reproduced locally (two full runs on the same commit passed in about 70 s).
- Influence: Claude added pytest's built-in `faulthandler_timeout=120` with `faulthandler_exit_on_timeout`, so a stuck test prints every thread's stack and ends pytest, and set a 15-minute step timeout as a backstop. Test code and behaviour are unchanged.
- Validation: A deliberately sleeping test with `-o faulthandler_timeout=3 -o faulthandler_exit_on_timeout=true` printed the stack dump and exited with status 1 after 3 s. The repository suite with the same options passes locally. The root cause of the hang is still unknown; the dump from the next occurrence should identify it.
- PR or commit: [PR #184](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/184), branch `ci/test-hang-timeout`.
- Student review status: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.

- Merge integration (PR #184, 2026-12-04, ChatGPT, AI-GENERATED): reconciled the concurrent provenance additions using the latest main as the baseline; preserved all existing entries and the three previously recorded student review updates, and added entry 110. Verified that only the intended CI workflow and testing documentation changes were carried forward. Student review and combined CI verification pending.

### Checkout validation, persistence and retry (#149)

- Responsible student: Thomas (`@Tc2006415`), issue owner.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Artifacts: `frontend/cart.html`, `frontend/cart.js`, checkout browser, service, repository, API and cancellation-replay tests, README and testing guide.
- Purpose and influence: Thomas confirmed the address requirement, continued access to Remove and receipt recovery, and the old/new server-total notice. Codex implemented the cart controls and wrote the regression tests. A separate Codex review exercised retries that could still create a purchase, a cart filled by another tab, and an interrupted removal.
- Validation: Chromium reproduced the checkout and retry failures before their fixes. Isolated API and repository checks exercised failed order saves, conditional cart resets, missing restaurant data and real cancellation followed by checkout replay. The cancelled receipt retained the original purchase fields.
- Code and review: [Issue #149](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/149), branch `feature/149-checkout-reliability`. [Peer review on PR #187](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/187#pullrequestreview-6199362080).
- Thomas completed the walkthrough on 2026-12-04. He explained that retrying checkout with the original cart ID and revision finds the saved receipt. Adding a drink changes the cart revision, so the reset leaves the newer cart and its drink intact.

### Entry 116: Run browser tests in their own CI process

- Student(s): Sreeram Nara (`SreeramNara`).
- Artifact: the test steps in `.github/workflows/ci.yml` and the CI note in `docs/TESTING.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Stop the intermittent CI hang. With Entry 110's stack dump, `validate` on PR #178 (run 47452560716) showed it: right after the browser tests, the first in-process `TestClient` request in `tests/test_authorization_matrix.py` waited forever in `anyio.from_thread.start_blocking_portal` for its event-loop thread to exit.
- Influence: Claude split the test step in two. API, service and contract tests run first; the browser tests (which start a live server and Playwright in-process) run in their own pytest process. Each step has a 10-minute limit and keeps the stack-dump options. No test code changed.
- Validation: both commands pass locally on the same commit. Every local hang-free run already used separate processes. The root cause inside anyio/Playwright is not proven; the split removes the only ordering in which the hang has appeared, and the dump options stay in place to catch any repeat.
- PR or commit: Branch `ci/separate-browser-process`.
- Student review status: Sreeram Nara reported on 2026-12-04 that he has read this change and can explain it. This is his own statement, not an agent check.

- Integration follow-up (PR #188, 2026-12-04, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): reconciled the concurrent #149 checkout documentation and provenance with Entry 116 and added copyable POSIX and PowerShell commands for separate-process CI reproduction. Preserved the original CI implementation and Sreeram's recorded student review. Validation: compared both branches' changes and preserved the checkout documentation; fresh integrated CI and requesting-student review pending.

### Entry 111: Two-container Docker deployment (#161)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student and issue assignee.
- Artifact: `docs/milestone3/` Dockerfiles, build-context exclusions, Compose/proxy configuration, demo launcher, smoke checker, deployment guide, and setup documentation.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Package the current frontend and backend with repeatable isolated demo data and a same-origin API.
- Influence: Generated the Docker packaging and browser smoke checker; reused the existing demo provisioning and authentication rather than introducing new business logic.
- Validation: Inspected the existing routes, demo provisioning, JSON store configuration, browser tests, and frontend form selectors. Docker execution and browser validation are pending; the local agent environment does not have Docker.
- PR or commit: `bc8b4a3b8a259d287e2d67572b4950463ca5c87b`, branch `feature/161-docker-compose`.
- Student review status: Pending student walkthrough and peer review.

### Entry 112: Docker deployment review follow-up (#161, PR #178)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: `docs/milestone3/nginx.conf`, `docker_smoke.py`, `DOCKER_SETUP.md`, and this provenance record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address the Docker deployment review feedback.
- Influence: Serve sign-in at the packaged entry URL, exercise it in the smoke checker, restore a bounded request size, document the release tag requirement, and renumber the earlier entry to avoid known duplicates.
- Validation: Inspected the review and branch files; runtime verification remains pending in Docker CI. Final provenance numbering must be reconciled when concurrent PRs merge.
- PR: [#178](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/178).
- Student review status: Pending student walkthrough and peer review.

### Entry 113: Docker review fixes and regression checks (#161, PR #178)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: Frontend catalog navigation links and legacy restaurant hash handling, `docs/milestone3/nginx.conf`, `docker_smoke.py`, Docker CI workflow, setup guide and this record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Fix the catalog navigation, base-only pytest collection, and backend replacement regressions reported on PR #178.
- Influence: Applied the explicit catalog links from #177, preserved existing restaurant deep links, renamed the standalone checker, configured Docker DNS resolution and added CI checks for the three regressions. Integrated current main and retained all provenance entries.
- Validation: Inspected main and the reviewed branch, the review reproductions, the existing browser selectors and Docker configuration. Automated checks on this revision remain pending; no local Docker execution claimed.
- PR: [#178](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/178).
- Student review status: Pending student walkthrough and peer review.

- Merge reconciliation for PR #178 (Codex, AI-ASSISTED, requested through the reviewer's account): retained the sign-in and legacy-link implementation already merged in PR #177 and kept both branches' provenance entries. Verified the account module matches main and compared both provenance additions. Student walkthrough status remains pending.

### Entry 114: Docker DNS recovery review follow-up (#161, PR #178)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: `docs/milestone3/nginx.conf`, `.github/workflows/docker-smoke.yml`, `docs/milestone3/DOCKER_SETUP.md` and this record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address intermittent Nginx 502 responses after backend replacement reported in the latest review.
- Influence: Replaced the shared dynamically resolved upstream with request-time Docker DNS resolution, retained the original API URI and headers, and extended CI to exercise three backend IP changes with sustained recovery and unchanged frontend identity.
- Validation: Inspected the failed hosted CI log, which showed connections to the retired IP, and reviewed the existing proxy and workflow. Fresh container execution and student walkthrough remain pending.
- PR: [#178](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/178).
- Student review status: Pending student walkthrough and peer review.

### Entry 115: Docker driver roster and main integration (#161, PR #178)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: `docs/milestone3/backend.Dockerfile`, `backend.Dockerfile.dockerignore`, `docker_smoke.py`, `DOCKER_SETUP.md`, setup documents and this record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address the latest review by integrating main, preserving provenance, and packaging and verifying the merged driver roster.
- Influence: Included the immutable roster in the backend image, reused the existing seeded Ready order and manager session to test listing drivers, creating a delivery, assigning a driver and reading the saved assignment after recreation. Retained main's changes and renumbered only the four Docker entries to avoid conflicts.
- Validation: Inspected main's delivery API, schemas, roster, demo seeding, browser session implementation and both branches' changed paths. Hosted Docker and validate results and responsible-student walkthrough remain pending.
- PR: [#178](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/178).
- Student review status: Pending student walkthrough and peer review.

### Entry 118: Docker smoke sign-in race and main integration (#161, PR #178)

- Student(s): Gwantana Kiboigo (`gwan-kib`), requesting student.
- Artifact: `docs/milestone3/docker_smoke.py`, README and this provenance record.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: Address Sreeram's reported browser navigation race in the Docker smoke check.
- Influence: Retained the real browser sign-in and HTTP status assertion, waited for staff workspace navigation, and read the role-specific token from session storage rather than the discarded login response body. Integrated main's checkout reliability changes and preserved all provenance records.
- Validation: Inspected the failed CI report and verified the session keys and staff navigation destinations against the frontend source. Fresh hosted Docker and validate checks and responsible-student walkthrough remain pending. The separate CI process fix is tracked in PR #188.
- PR: [#178](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/178).
- Student review status: Pending student walkthrough and peer review.

- Integration follow-up (PR #178, 2026-12-04, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): integrated merged #188, preserving Entry 116 and the Docker deployment records. The earlier Docker smoke and validate runs on `45429a8` passed; #188's separate-process validate also passed. Fresh combined CI and student walkthrough remain pending.



### Entry 107: Shared staff authorization refactor (#164)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #164.
- Artifact: `app/services/staff_access.py`, the delegating changes in `app/services/restaurant.py`, `app/services/delivery.py` and `app/api/routes/deliveries.py`, `tests/test_staff_access.py`, `docs/milestone3/REFACTOR_164_STAFF_ACCESS.md`, and the corrected shared-helper note in `docs/AUTH_DESIGN.md`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Remove the duplicated staff role-and-assignment check that integration (#152, with #151/#153 next) was multiplying, and record the decision.
- Influence: Claude found the evidence: AUTH_DESIGN's promised helper was never implemented, and #152 had copied `RestaurantService`'s check. It extracted the single `StaffAccess` collaborator, moved both services onto it without changing behaviour or check order, and wrote the decision record with alternatives and limitations.
- Validation: the #160 authorization audit (126 cases) and all existing tests pass unchanged before and after. The new `tests/test_staff_access.py` passes 8. `python -m pytest -q --ignore=tests/browser` passed 1144.
- PR or commit: Branch `refactor/164-shared-staff-access` (built on `feature/160-authorization-audit`).
- Student review status: Sreeram Nara reported on 2026-12-03 that he has read this code and can explain it. This is his own statement, not an agent check.

- Merge integration (PR #182, 2026-12-04, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): reconciled concurrent additions to `docs/PROVENANCE.md` using current main as the baseline, retaining all existing records and Entry 107. Compared both branches' changed paths and retained the seven other refactor files unchanged. Integrated [CI](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47473414373) and [Docker smoke](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47473414337) subsequently passed for the PR #182 merge commit. Requesting-student review of the AI-assisted merge reconciliation is not independently confirmed. Thomas later [confirmed affected-owner agreement](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/182#issuecomment-7432373515).

- Completion-evidence follow-up (#164, 2026-12-04): Student: Gwantana Kiboigo (requested follow-up). Label: AI-GENERATED. Tool: ChatGPT. Artifacts: `docs/milestone3/REFACTOR_164_STAFF_ACCESS.md`, `docs/AUTH_DESIGN.md`, and this provenance entry. Purpose/influence: reconciled the stale pending-agreement wording with Thomas's public reply, linked the observed integrated CI and Docker results, and corrected documentation of the implemented StaffAccess interface and merged #153 call path. Validation: inspected PR #182, its review and owner comments, the merged source and hosted workflow results; no fresh local application test run or student/peer approval of this follow-up is claimed. See [#164](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/164) and the linked follow-up PR.

### Manager menu editor (#169)

- Responsible student: Thomas (`@Tc2006415`), issue owner. Verbal approval of the implementation reported by Gwantana Kiboigo on 2026-12-04; not a direct written statement from Thomas. Peer review: [PR #189 approval](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/189#pullrequestreview-6200268034).
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: The user confirmed that managers should see saved values immediately and customers should see them on the next menu load. Codex implemented the item form, wrote the browser tests, and updated the setup, testing, and M3 demo instructions.
- Artifacts: staff editor HTML, JavaScript and styles, staff access message, menu and restaurant editor browser tests, README, and the linked guides.
- Verification: Chromium reproduced the missing controls before implementation. With isolated stores, a manager created an item at $6.00 and changed its price to $7.50. The customer refreshed an existing cart, purchased at the new price, and reopened the original $6.00 receipt. Tests also exercised rejected drafts, assignment loss, a gateway timeout after a successful create, and concurrent edits in two staff tabs.
- Test run: With `REQUIRE_BROWSER_TESTS=1`, the final `python -m pytest -q -o faulthandler_timeout=120 -o faulthandler_exit_on_timeout=true --tb=short` passed all 1,374 tests. An earlier local suite attempt stopped at the 120-second timeout.
- Code: [Issue #169](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/169), branch `feature/169-manager-menu-editor`.
- [PR #189 review follow-up](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/189#pullrequestreview-6200171596). Codex reproduced the retry and access-state failures in Chromium, preserved the recovery warning after closing the dialog, and applied the current access restriction when displaying a delayed create response. All 12 menu-editor browser cases passed locally after integrating #182. Gwantana reported Thomas's verbal confirmation following the re-review on 2026-12-04. This is teammate-reported confirmation, not independent verification of the walkthrough.

### Entry 117: Cancel Order on My Orders (#154)

- Student(s): Sreeram Nara (`SreeramNara`), assignee of #154.
- Artifact: the cancel controls in `frontend/orders.js`, `frontend/orders.html` and `frontend/styles.css`, the README feature line, and `tests/browser/test_cancel_order_browser.py`.
- Label: `AI-GENERATED`.
- AI tool: Claude (Anthropic).
- Purpose: Finish #154's remaining work after #185 (#151) merged. An active customer cancels their own Pending or Confirmed order from the Active list or the receipt.
- Influence: Claude added a two-step control (**Cancel order**, then **Yes, cancel order** or **Keep order**) that calls `PATCH /customers/me/orders/{id}/status`. After success or any error, the list and receipt are refreshed from the backend. A 409 (for example, staff already started preparing) shows a clear message with the latest status. Controls appear only for an active customer, read from `/customers/me`, and only for Pending, legacy Placed or Confirmed orders. The backend still enforces every rule.
- Review follow-up (PR #186, Gwan and Thomas): Claude tracked in-flight cancellations by order ID so the list, receipt and a refresh can never send a second PATCH; kept reload failures in their own status lines and gave cancellation results a separate `#cancel-status` line that never claims a reload that failed; reported an unreadable `/customers/me` as "couldn't check" (with Refresh orders to retry) instead of treating it as inactive; and corrected the page's header comment.
- Validation: `tests/browser/test_cancel_order_browser.py` (11 cases) covers Pending, legacy Placed and Confirmed from the list; which orders offer the control (Out for delivery excluded); receipt cancel and **Keep order**; a 409 after the assigned restaurant user moves the order to Preparing through the real staff API, with both views updating; one PATCH while a receipt request is in flight and a refresh happens; a successful cancel followed by a 503 receipt reload; a 503 profile read; inactive customers; and deactivation after the controls were shown (backend 403). Full suite: 1210 API/service tests and 165 browser tests pass with `REQUIRE_BROWSER_TESTS=1`.
- PR or commit: Branch `feature/154-cancel-order`.
- Student review status: Sreeram Nara reported on 2026-12-04 that he has read this code, including the #186 review follow-up, and can explain it. This is his own statement, not an agent check.

- Review follow-up and merge integration (PR #186, 2026-12-04, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): added a generation guard to ignore stale customer-profile responses, invalidated pending profile reads on sign-out, and added a browser regression that releases an old active response after a newer inactive response. Integrated current main, preserving all concurrent provenance records and Docker/CI/staff-access changes. Validation: static source and merge-path inspection; fresh integrated CI and requesting-student walkthrough pending.

### Entry 119: Delivery pickup and completion (#153)

- Student(s): Thomas Chen (`Tc2006415`), #153 assignee.
- Artifact: Delivery status request, route and service; delivery integration, authorization and OpenAPI tests; README endpoint table, authorization matrix and M3 demonstration instructions.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose: Implement the pickup and completion rules in the agreed #148 contract using the merged #151 and #152 workflows.
- Influence: Codex wrote the tests, implementation and documentation. The service updates both statuses through the existing order replacement. The tests exercise staff and customer APIs, inject a replacement failure for each transition, then reload, retry, and check the purchase snapshot and reports.
- Validation: The focused test-first commit produced 25 expected failures and 214 passes before implementation. All 239 focused cases passed after implementation. The pull request records the broader verification. Automated review identified a stale test-module description, which was corrected.
- Commits: [Tests](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/c5deb8e) and [implementation](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/commit/81f7580).
- Review follow-up: Codex integrated the manager menu editor from PR #189, verified that its price-change walkthrough and provenance record were retained, and updated the #160 audit documentation to identify the tested delivery targets and remaining route coverage.
- Student review status: After walking through the code and tests on 2026-12-04, Thomas confirmed he can explain #153. He explained that a completion retry reads the saved order. If both statuses are `delivered`, it returns 200 without writing. If the order is still `picked_up` and the delivery is `en_route`, it retries the save.

### Menu item removal (#159)

- Responsible student: Thomas (`@Tc2006415`), issue owner. Thomas confirmed in chat that he completed the walkthrough and can explain both editor recovery cases: a saved availability change followed by a 504, and a stale second tab receiving a 404 after another tab removed the item. Gwan requested changes in PR #191.
- Label: `AI-GENERATED`
- AI tool: OpenAI Codex.
- Purpose and influence: The user confirmed how Remove differs from temporary unavailability. Codex implemented the manager action, stored lifecycle flag and catalog projections, and wrote the tests and documentation.
- Artifacts: restaurant API, schema and services, staff menu editor, authorization and OpenAPI contracts, checkout and browser regression tests, README and affected guides.
- Validation: Before implementation, the two API regressions returned 405 and Chromium could not find Remove. Isolated tests exercised the assigned manager's removal, stale cart rejection with unchanged storage, receipt history and detail, and receipt replay. Chromium exercised the separate availability and removal controls. Two additional failing browser checks guided integration with #169’s recovery UI for unconfirmed edits and removals.
- Code: [Issue #159](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/159), branch `feature/159-menu-deactivation`.

- Review follow-up for [PR #191](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/191): OpenAI Codex updated the staff menu editor and added two Chromium regressions. Both tests failed before the fix because a stale row became editable. Both passed after the fix. One commits an availability change and replaces its response with a 504. The other uses two signed-in manager tabs and receives a real 404 when the second tab tries to remove the same item. The walkthrough provided in chat covered staff authorization, cart recovery, saved receipts, and these two browser cases.

- Merge integration (PR #191, 2026-12-04, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): reconciled current main after PR #190, retaining both delivery and menu-removal provenance records and combining the authorization and OpenAPI test entries. Verification: static three-way merge and diff inspection; integrated CI and Docker smoke results pending at commit creation.

### Staff order and delivery management (#155)

- Responsible student: Gwantana Kiboigo (`gwan-kib`), issue assignee. Student walkthrough and independent peer review pending.
- Label: `AI-GENERATED`.
- AI tool: ChatGPT.
- Purpose: implement the browser fulfillment workflow specified in #155 using the already merged #148/#151/#152/#153 API contract.
- Influence: generated the staff queue, navigation, state-based actions, refresh and error handling, isolated Chromium regression tests and documentation. Chose a separate page linked from the existing restaurant editor to avoid adding fulfillment requests to menu editing or changing backend behavior.
- Verification: AI-assisted source review; hosted CI/browser and Docker verification to be recorded in the PR when available. No independent local browser execution claimed.
- Review focus: access denial clears sensitive order data; no mutation is automatically retried; uncertain or rejected mutations force a fresh queue read and failed refresh hides stale actions.

- Pre-review follow-up: corrected the accepted-write feedback to distinguish a successful reload from an accepted mutation whose follow-up read failed; added a real successful-write/503-read regression, and refresh the queue on back/forward-cache restoration. These changes were identified during the AI-assisted self-review before requesting peer review.

- Peer-review follow-up (PR #192, ChatGPT, AI-GENERATED): addressed Thomas's three inline findings. Mutation success requires a matching OrderView or DeliveryView and confirmation against the refreshed queue; the assigned restaurant's Manage orders link no longer depends on a successful catalog read; keyboard focus returns to the changed order's next enabled control or heading. Added targeted Chromium regressions for malformed and mismatched responses, contradictory saved state, real catalog corruption, and later-row keyboard activation/completion. Source reviewed; new hosted checks pending at commit creation. Responsible-student walkthrough remains pending.

- Header UX follow-up (PR #192, ChatGPT, AI-GENERATED; requested by Gwantana Kiboigo): consolidated the shared header into primary navigation and account/cart utilities, retaining role-based access and placing the identity label beside its account control. Responsive wrapping uses matching DOM/keyboard order. Added eight desktop/mobile role-layout regression cases. Also corrected the unreadable-catalog regression to assert disabled form controls instead of Playwright's unsupported fieldset disabled matcher; the prior CI log showed the fieldset and all controls actually disabled (200 browser tests passed, one assertion failed). Fresh checks pending at commit creation.

- Integrated current main's concurrent provenance corrections before re-review; no application changes from main were overwritten.

- Second peer-review follow-up (PR #192, ChatGPT, AI-GENERATED): Thomas reproduced held Enter advancing multiple fulfillment stages after focus restoration. Added test-first Chromium cases for pickup and preparation on isolated real stores, then suppressed repeated Enter activation on the stable queue container while keeping normal focus restoration and distinct keypresses. Added the required page-purpose HTML comment. Reviewer reproduced the defect on the preceding revision; new test-first and fixed-revision hosted checks are pending at commit creation. No local browser execution or student walkthrough claimed.

### M3 integration and regression checks (#163)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue owner.
- Artifact: `tests/test_deliveries.py`, `tests/browser/test_role_navigation_browser.py`, `tests/browser/test_menu_editor_browser.py` and the M3 evidence matrix in `docs/TESTING.md`.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose: Verify checkout, fulfillment and reporting against one real order and map the five demo scenarios to repeatable checks.
- Influence: Codex extended the existing integration and browser cases and documented the evidence. It reused the project's isolated stores, fixtures and CI jobs.
- Validation: Codex inspected the changed tests against the implemented routes, UI controls and test fixtures. The PR records execution results and links to the CI and Compose evidence.
- PR or commit: [PR #194](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/pull/194).
- Student review status: Responsible-student walkthrough and peer review pending.


### M3 evaluator documentation and Scrum reconstruction (#165)

- Student(s): Gwantana Kiboigo (requested documentation follow-up).
- Artifact: `README.md`, `docs/milestone3/EVALUATOR_GUIDE.md`, `DOCKER_SETUP.md`, `DEMO_DATA.md`, `M3_WORKFLOW_CONTRACT.md`, `docs/DATA_MODEL.md`, `scrum/M3-SCRUM-PLANNING-2026-11-27.md`.
- Label: AI-GENERATED.
- AI tool: ChatGPT.
- Purpose and influence: synthesize the existing M3 evaluator instructions, five documented scenarios, source/contract evidence, release gates and Scrum backlog/PR history. The planning date is derived from GitHub UTC timestamps converted to Kelowna time; the record is not invented meeting minutes. Retrospective observations are linked to merged work, not asserted verbal team decisions.
- Validation: inspected main `fe845ec`, Compose and seed docs, live-contract test definitions, route declarations, actual issue/PR history, and passing [CI](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47489188005) / [Docker smoke](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/actions/runs/47489187968). No new local test or archive-only execution, Canvas re-read, independent teammate verification or student sign-off claimed. Follow-up PR linked to [#165](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/165).

### M3 archive verification and release (#166)

- Student(s): Gwantana Kiboigo (`gwan-kib`), issue owner.
- Artifacts: The M3 release branch workflow, release scenario checker, and prepared Canvas handoff.
- Label: `AI-GENERATED`.
- AI tool: OpenAI Codex.
- Purpose and influence: Codex wrote the release automation and handoff. The workflow locks the assessed commit, builds both images from it, loads the archives on a separate runner, exercises the existing browser smoke and five release scenarios, and publishes and verifies those exact bytes.
- Validation: The release workflow records the archive, browser, API, and checksum checks. The assessed application's code and data come from the pinned main revision. See [#166](https://github.com/gwan-kib/COSC-310-Lab-Food4Thought/issues/166) for actual release evidence.
- Student review status: Responsible-student walkthrough and independent packaged-run sign-off pending.
