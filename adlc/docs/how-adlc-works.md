# How ADLC Framework works

ADLC Framework runs engineering work through one gated workflow. Specialist agents do the work, deterministic validators decide what a command can decide, and people approve what leaves the machine. It is active in repositories that carry a `.adlc/` folder. The core workflow is the same for every product. A pack adds that product's tools and knowledge. A repository that is not on the default pack uses `python -m adlc pack --set generic`.

## What it takes as input
- **The request:** a story, bug, documentation change, test run, or other task. At intake ADLC names the task type, shows every state that path will walk, and waits until you confirm. Every task then links a GitHub issue or Jira item; if there is none, ADLC drafts one and creates it only when you approve, or you waive it with a reason.
- **Requirements:** the story, the design document where the path needs one, and the OpenAPI contract where an API exists.
- **The module's `.adlc/` folder:** how this repository builds and tests, default paths, known issues, its test suite.
- **The code that actually runs:** agents read the source and dependencies rather than assume.

## Which path a request takes

| Work | Task type | What the path does |
|---|---|---|
| Feature or story | `feature`, `story-development` | Requirements, design, tests before code, two reviews, system tests, pull request |
| Bug, functional, security, or performance fix | `bug-fix` and the matching issue-fix names | A failing test first, then the fix, reviews, and the pull request. A security fix is at least L3 |
| Confirmed small bug | `bug-fix-fast` | Failing test, fix, one review, pull request |
| Documentation only | `documentation` | File list, edit, one review, pull request. No build and no system tests |
| Write or automate tests | `test-automation`, `test-case-development` | Cases from the criteria, then the suites |
| Run existing tests | `test-case-run` | Run the suites and write the report. A failure can go to triage. No code edit and no pull request |
| Refactor, upgrade, migration, consolidation | the matching type | The checks that type needs, then the pull request |
| Incident, release, onboarding, dev tooling | the matching type | The short path for that work |

A code change keeps its reviews and tests. `KNOWLEDGE_UPDATE` can be skipped at intake when that state owns no required gate. A shorter task type is the way to take a different path.

## Who acts at each stage

| Stage | Who acts | What comes out | Human part |
|---|---|---|---|
| Intake | orchestrator | task type, risk tier, the path | confirm the path, or ask for another type |
| Input check | orchestrator | ticket | confirm, create, or waive the ticket |
| Requirements and acceptance review | requirement-analyst, acceptance-reviewer | numbered acceptance criteria | answer open questions |
| Impact, design | impact-analyst, solution-architect, and specialists where the path needs them | impact map, options | approve material design |
| Test design and review | sdet-architect, testcase-designer, testcase-reviewer | tests from the criteria, before code | |
| Plan, repo ready | orchestrator | approved file paths, branch | choose the base branch |
| Implementation | software-developer, database-engineer | code and unit tests, inside the approved paths | approve a change of scope |
| Validation and unit tests | validators | gate results with evidence | |
| Code review | code-reviewer, then fresh-context-reviewer when that state is on the path | findings | |
| System tests | the module's own suites | results on the named environment | name the environment |
| Quality gate, commit, PR | orchestrator | signed-off commit, PR | approve commit, push, and PR |
| Report | orchestrator | final report | approve the ticket closure comment |

Each task type walks only the states on its path. Documentation does not run impact analysis, a build, or system tests. A test-case run does not edit code.

## What the validators enforce
| Enforced by a command | Left to reviewers and you |
|---|---|
| State order, required gates, single-use human approvals | Whether a design is good |
| Every acceptance criterion traced to code, tests, and results on the branch | Correctness beyond what tests and reviews cover |
| Coverage of changed lines, secrets, DCO sign-off, changed files inside approved paths | Business truth of a criterion you approved |
| Three repair attempts per track, then escalation | The content of a hand-written evidence record, beyond its required fields |
| Unit, system, and regression evidence from `adlc run` | |

## What a person must approve
The path at intake. Commit, push, and PR. Creating or waiving a ticket and subtasks, and closure comments. Material design. A change outside the approved paths. A changed expected result. Filing an application bug. Waivers, each with a follow-up or an accepted reason. Skipping `KNOWLEDGE_UPDATE`. Leaving an escalation. Any deployment, which is non-production only.

Disabled for everyone: production deployment, force-push, merging a PR, deleting branches.

On Cursor, one chat keeps one model. `adlc status` names the model for the current state, and you switch the chat at that boundary.

## Where to go next
[README](../README.md) for install and day-to-day use · [roles](agents-by-role.md) · `core/workflow.yaml` for the exact states and guards.
