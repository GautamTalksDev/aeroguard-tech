# Contributing to AeroGuard

Start with the [README](README.md) for installation and the
[documentation index](docs/README.md) for guides relevant to your change.

## Find the right package

The root `package.json` defines workspace commands. The Python API lives in
`packages/api`, and the React dashboard lives in `packages/dashboard`.
Run commands from the repository root unless a guide says otherwise.

Use [ARCHITECTURE.md](ARCHITECTURE.md) to understand how the components fit
together before changing an integration between them.

## Prepare a change

1. Check `git status --short` to identify any work already in progress.
2. Create a branch with a name that describes the intended change.
3. Keep edits focused on the feature, fix, or documentation being improved.
4. Update the relevant guide when a command, configuration option, or workflow changes.
5. Review the diff before staging files.

Prefer explicit file paths when staging so unrelated local work stays separate.
Keep generated files and local configuration out of documentation changes.

## Documentation changes

Documentation contributions can improve onboarding, explain an existing feature,
correct a command, or help readers find the right guide.

- Use relative links for other files in this repository.
- State the working directory for commands that run inside a package.
- Label example output so readers do not confuse it with a current test result.
- Use placeholders for credentials in configuration examples.
- Check filenames and script names against the current checkout.
- Keep runtime files, dependency manifests, and lockfiles out of a prose-only change.

The root documentation index is a navigation aid. Keep detailed instructions in
the package guide that owns them, and link to that guide from the index.

## Choose validation for the change

| Change | Suggested validation |
| --- | --- |
| Markdown prose or navigation | Review rendering, relative links, and `git diff --check` |
| API behavior | Run relevant API tests; see the [testing guide](packages/api/TESTING.md) |
| Dashboard behavior | Run the dashboard build and lint scripts, then inspect the affected UI |
| Service integration | Check service availability and run the relevant end-to-end tests |

The dashboard scripts are defined in `packages/dashboard/package.json`.
The root `npm run test:all` command checks services before running end-to-end
tests, so prepare the local services first.

If validation is blocked, record the command and the reason. Distinguish an
existing checkout problem from a failure introduced by the change.

## Prepare the review description

Describe the problem, the resulting behavior or documentation improvement, and
the validation performed. Include any setup required to reproduce the result.
For documentation-only work, say which guides changed and confirm the scope of
the diff.

A useful review description answers:

- What can a reader or user do more easily after this change?
- Which files or package areas are affected?
- What checks were run, and what could not be checked?

## Report an issue

Include the command or action that triggered the issue, the expected result,
the observed result, and the relevant package. For startup or integration issues,
include whether the environment uses mock services or external dependencies.
Remove credentials and private data from logs before sharing them.
