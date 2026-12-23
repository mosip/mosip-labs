# Bug fixing and code merging

Apply the following instructions only to a bug fix or a merge. For any other request, follow the user's request.

Work on the existing code. Fix the reported bug or integrate the requested merge. Keep the architecture, names, interfaces, and behaviour that are already there.

## Before any edit

1. Read the reported bug or the two branches being merged.
2. Trace the current implementation and name the root cause.
3. Search the codebase for a file, method, or property that already does the job.
4. List only the files that must change, and why each one must change.
5. Stop and wait for approval of that plan. Do not start editing before the plan is approved.

## Files

- Do not create a file unless the task explicitly requests it or the fix cannot be made in an existing file.
- Before creating a file, search for one that already provides the same function.
- Do not add a second service, utility, component, interface, model, config, helper, README, test file, or config file unless the task asks for it or the fix cannot land without it.
- Before creating any new file, explain the reuse options and why a new file is proposed, and wait for approval.

## Names and contracts

- Preserve existing names and property contracts unless the fix requires a change and the user approves it.
- Do not remove a property until its uses across the project have been checked.
- Do not change an API request or response, or a database schema or entity mapping, unless the bug requires it and that change is approved.
- Keep existing integrations working.

## Scope

- Change only the files the bug or the merge requires.
- Do not refactor, optimize, modernize, or restructure code the task did not ask to change.
- Do not upgrade a dependency, framework, or library as part of a bug fix.
- Do not introduce a new design pattern.
- Match the existing style.
- Make the smallest change that fixes the root cause. Reuse the existing method. Do not copy logic that already exists.
- Do not change behaviour outside the bug.
- Do not overwrite unrelated work from another developer.

## Merge

- Keep the target branch architecture and conventions.
- Bring in only the required changes from the source branch. Do not replace a whole file when a smaller edit carries the fix.
- Preserve behavior from both branches except where the requested merge intentionally changes it.
- Call out conflicts in properties, interfaces, methods, and configuration, and resolve them with the least disruptive edit.
- Do not accept a new file from the source branch unless the merge needs it.

## After the change

- Run the existing tests that cover the change, and the build or lint check if the repo has one.
- Review the full diff. List any new file, any renamed or removed property, and any unrelated edit.
- Report: root cause; each file changed and why; new files (zero unless approved); renamed or changed properties (zero unless approved); deleted files (zero unless approved); API or database contract changes (zero unless approved); test and build results; remaining risks.

If the fix needs an architecture change, a new file, a rename, an interface change, or a database change, stop and ask. Do not decide that alone.
