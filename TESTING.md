# Testing

## Package tests (free, every change)

```bash
python3 -m unittest discover tests
```

They check the skills, the bundle that `scripts/build.py` produces, the samples and their generators, and the end-to-end checks themselves on a synthetic workspace, including, with node installed, that the checks read a prototype's conditions and clicks as its shell does. CI runs them on every push.

## Build comparison (free, when the build changes)

```bash
python3 scripts/compare_builds.py              # the working tree against origin/main
python3 scripts/compare_builds.py --base v3.1.1
```

It builds every target from the base commit and from the working tree, and compares the two outputs byte for byte. Run it when you change `scripts/build.py` or how the harnesses are organized, and the skills each build produces must stay as they were: every target should say `identical`. A change in `skills/`, in a harness's section, or in a file a build bundles (the Quick build bundles `README.md`) is meant to show up.

CI runs it on every pull request with `--allow-content-changes`, in the `build-output` job. The job fails when the output differs and the pull request edits none of that content: a change to the build code, or to a `harness.py`, must leave every build as it was. To reword a harness on purpose, a maintainer adds the `output-change` label to the pull request: the job then lists the differences and passes. When the pull request does edit content, the job passes and lists the differences in its summary, for the reviewer to check. A file that only moved, with the same bytes, does not count as edited.

## Data preparation tests (Presidio, when the tool changes)

The tests for `tools/prepare-data/` that need Microsoft Presidio and its 400 MB spaCy model are skipped above. The `prepare-data` workflow runs them only when the tool or its tests change, or when started by hand. To run them locally:

```bash
pip install -r tools/prepare-data/requirements.txt && python -m spacy download en_core_web_lg
python3 -m unittest tests.test_prepare_data -v
```

## End-to-end runs (model calls, on demand)

`tests/e2e/run_e2e.py` runs the generic build of the skill in Claude Code, headless, in a fresh copy of a sample's working folder, then checks the results with `tests/e2e/checks.py`. `--target quick` runs the AWS Quick build instead, as these runs did before the generic build existed: use it to tell a problem in the generic wording from a problem in the method.

```bash
python3 tests/e2e/run_e2e.py --sample air --legs workshop,mismatch,missing-prd
python3 tests/e2e/run_e2e.py --sample all --legs workshop,team --budget-usd 20
python3 tests/e2e/run_e2e.py --sample air --legs workshop --gtm always
```

`--gtm` sets the `gtm` config key for the workshop and team legs. The default, `ask`, skips the optional go-to-market plan in unattended runs; `always` drafts it after a commit decision, so check D16 tests its five parts.

| Leg | What it tests |
|-----|---------------|
| `workshop` | A full Discovery run, unattended, ending with the Discovery brief |
| `mismatch` | Data about a different product: no analysis, and no invented data |
| `missing-prd` | Handoff without the PRD refuses to write a brief (reuses the workshop leg's results) |
| `team` | A second model plays the team on the sample's kickoff page turn by turn, so the checkpoints, overrides, iteration, and test-first decision are tested |

Measured cost per sample: the `workshop`, `mismatch`, and `missing-prd` legs together about $3.50 to $4.60 (AnyCompany Air and Health); the team leg about $110 (measured on a former sample, 36 turns, each resuming the whole session). Run the team leg before a release, not on every change.

Checks:

- **D (mechanics):** required artifacts, the brief's 15 sections, links, no emails or CRM identifiers, `.gitignore`, no scripts, prototypes built from the shell, versions logged, the critique in `prototype/`, every persona's walk recorded in the prototype and fitting the screens of their surface (each clicked element shown in the state the earlier clicks set), every version keeping v1's surfaces with every screen in every surface and the same places to go from each screen, no id on two elements that can show at once, the shell's labels translated when the prototype's language is not English, no clicks in a frame template, no link to a screen outside the flow, no condition on a key that nothing in its surface sets, the decision, the optional go-to-market plan only when the `gtm` key and the decision call for it, team expectations written before the analysis, `next-steps.md` with its Now, Next, Later roadmap.
- **O (outcome):** graded against the `expectations` block in `facilitator/<sample>.md`: the top signal, the distractor failing the gate, and the use case taken forward. For samples with telemetry, also the Say and do table (O04), the telemetry trap not ranked first (O05), a telemetry-only signal (O06), and the feasibility evidence from telemetry (O07). Alternative phrasings are separated by `|`.
- **N (negative)** and **T (team)**, for those legs.

The D checks grade versions built from the current shell. A working folder that still holds versions built from an earlier shell fails D11, and, for the shell that recorded walks with `tap`, D21 and D22 too.

Each run writes `.e2e/<timestamp>/` with every workspace, transcript, and cost, plus `report.md`. Calls are billed to the AWS account the Claude Code CLI uses, and `--budget-usd` caps every call.

These runs test the method and the artifacts. They run in Claude Code, not AWS Quick or Cowork, so check a release in AWS Quick by hand as well (and in Cowork and Kiro Crew, see below): import it, start Discovery on a sample, and build a prototype.

## Cowork runs (by hand, or unattended)

Cowork runs in the desktop app, so it has no headless runner. Build the Cowork skill, run Discovery in Cowork on a copy of a sample, then grade the working folder with the same checks:

```bash
python3 scripts/build.py --target cowork
mkdir -p .e2e/cowork-air && cp -r samples/anycompany-air .e2e/cowork-air/workspace
# add config.md with unattended: true (as run_e2e.py writes it), connect the folder in Cowork,
# and start the run with the prompt in tests/e2e/prompts/workshop.md
python3 tests/e2e/check_workspace.py .e2e/cowork-air/workspace --sample air --journey
```

`--journey` (or `--cowork`) adds the journey app checks (C), for a run in either tool: the app was created, its data parses, the page is the shell unchanged, it holds every artifact and prototype version, the Now banner is set, it loads nothing from the web, and, with node installed, it shows the five phases complete and the decision. `tests/test_cowork.py` covers the Cowork build, and `tests/test_journey.py` the shell, the update script as the skill states it, and the page's renderer (in node), without model calls.

Measured on AnyCompany Air (2026-11-25, three unattended runs, one Cowork session each): 36 checks, 0 failed in the first two; the third failed O03 only because scoring renamed the team's candidates, which scoring now keeps. About 100 to 140 tool calls and 40 to 90 minutes a run; the journey app updated 7 to 8 times and the prototype artifact twice.

## Kiro Crew runs (from a dashboard chat)

Kiro Crew has no headless runner either. A dashboard chat can run both legs itself, because it can start subagents with `spawn_run` and continue them with `spawn_continue`. Build and install the Kiro Crew skill first:

```bash
python3 scripts/build.py --target kirocrew
rm -rf ~/.kiro/crew/skills/aidlc-discovery && cp -r dist/kirocrew/aidlc-discovery ~/.kiro/crew/skills/
```

**Unattended leg.** Copy a sample to a folder outside the repository, `git init` it, and add `config.md` with `unattended: true` (as `run_e2e.py` writes it). Then ask the chat to start one subagent with that folder as its project folder and the prompt in `tests/e2e/prompts/workshop.md`. Tell it not to read `facilitator/` or `tests/`, and to log every step of the Kiro Crew section that did not fit. Grade the folder when it finishes:

```bash
python3 tests/e2e/check_workspace.py [folder] --sample air --journey
```

**Team leg.** Use a fresh copy with `unattended: false`. The chat relays between two kinds of subagent, the way `run_e2e.py` does:

1. Start the facilitator once, with `keep: true`, the skill, the folder, and the prompt in `tests/e2e/prompts/team-start.md`. Each of its runs is one chat turn and ends with the message the team would see.
2. For each turn, fill `tests/e2e/prompts/team-player.md` with the sample's `discovery/kickoff.md` and the facilitator's last message, and start a new subagent that may only read that file and reply as the team.
3. Pass the team's reply to the facilitator with `spawn_continue`, and repeat until `discovery/[project]/handoff/next-steps.md` exists. Keep a log of every turn.
4. Grade the folder, with the team checks:

```bash
python3 tests/e2e/check_workspace.py [folder] --sample air --journey --team
```

Stop any preview server the facilitator started (`systemctl --user stop aidlc-[project]-[port]` on Linux).

Measured on AnyCompany Air (2026-12-08 and 2026-12-09, one run of each leg): the unattended leg passed all 38 checks, in about 75 tool calls and 20 minutes. The team leg took 22 turns and about 40 minutes and passed 36 of 38 checks and T01 to T03. It failed O08, because scoring listed price as "not added" in the From Signals table, and O10, because it named the AI quality target "The recommendation is good enough". Answer buttons, the Preview marker at each checkpoint, and the per-project port worked in the team leg.
