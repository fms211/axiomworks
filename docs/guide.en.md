# AxiomWorks User Guide

Follow one simulated reading from source checks through writing, review and handover.

## Run your first local review

Start with a complete local copy of axiomworks and Python 3.11 or later. The offline tools use the standard library and run without an account or credentials. Open a terminal at the repository root.

### Run the example

```sh
python --version
python tools/aw.py doctor
python tools/aw.py plan "SDK" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

| Command | What to check |
| --- | --- |
| doctor | Check your Python version, 19 skills, 15 role profiles and the available local tools. |
| plan | Look for S3, one chapter and collaboration mode I. Review the proposed roles and stages before assigning the work. |
| demo | Reads `examples/review.json` each time. Open `output/demo/review.html`, add a note and export the decisions as JSON. |
| verify | Review the repository checks. For each failure, keep the command, working directory and version so you can repeat the check. |

### Hand the plan to Codex

`plan` creates a local proposal. To begin work, open a new Codex task with the installed skill. Give it the plan, the input paths and a specific outcome. Try the request below to start a discussion.

> $axiomworks Compare the two versions in examples/mica/request.md. Explain the factor of ten between the first readings. Show the evidence, a correction and one command to retest.

### Meet the teaching example

The teaching sensor in `examples/mica` returns 235 in tenths of a degree Celsius on revision A. Revision B returns degrees Celsius directly. Both should display 23.5 °C. The review exercise uses the separate Kestrel demo report.

## Install and call the skills

Use a sandbox to inspect the target paths first. For your own Codex tasks, choose either standalone skills or the local plugin.

### Rehearse in a sandbox

```sh
python installer/install.py plan --home .local/sandbox
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

`--home` selects the target. Check `status` for `managed 19` skills, `managed 15` roles and `conflicts 0` in both groups. Keep the same target for each rehearsal step.

### Install standalone skills for your account

```sh
python installer/install.py plan
python installer/install.py install
python installer/install.py status
```

Omitting `--home` targets the current user's home directory. The installer places 19 skills in `~/.agents/skills/` and 15 specialist roles in `~/.codex/agents/`. The current conversation acts as coordinator A00.

### Use the local plugin

In a Codex CLI with plugin support, register the catalog from the repository root containing `.agents/plugins/marketplace.json`. The plugin supplies the skills. The last command adds only the specialist roles.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

### Check the entry points

In a new Codex task, call `$axiomworks` or `$sdk-documentation-expert` for standalone skills. For the plugin, find AxiomWorks in the picker or enter `$axiomworks:axiomworks` or `$axiomworks:sdk-documentation-expert`. Specify inputs, version, scope and acceptance criteria.

## Choose the scope and depth

Start with the action a reader should be able to complete. Choose how much content may change, what evidence is available and when to ask for a review. Each option can be set independently.

| Setting | How to choose |
| --- | --- |
| Scenario | S1 creates new material. S2 extends a product family using an existing baseline. S3 addresses a specific issue in existing work. |
| Collaboration | I proposes a draft and evidence. II pauses at milestones for review. III carries out and verifies work within the agreed scope. |
| Research | A checks specific uncertainties. B compares representative sources. C investigates the evidence in depth and explains conflicting claims. |
| Technical | T1 checks documents. T2 traces implementation in source. T3 checks delivered artifacts and performs authorized validation. |
| Writing | W1 formats. W2 polishes wording. W3 adds detail. W4 changes structure. W5 starts again from research and development. |
| Visuals | V1 annotations, V2 engineering drawings, V3 animation, V4 interaction, V5 simulation. Add a choice such as `--visual V2` when useful. |

### Limit the change

Choose `point`, `section`, `chapter`, `topic`, `product`, `family` or `site` for `--scope`. When a small change affects another page, list that location and explain the dependency before extending the edit.

```sh
python tools/aw.py plan "SDK reader test" --scenario S3 --scope section --mode I --technical T2 --json
```

### Read the proposal

Check `settings`, `skills`, `roles` and `stages`. Try `--team review` for peer review, `--review center` for the review page and `--knowledge proposal` for a knowledge entry draft. The `execution` value `proposal_only` identifies a local plan.

> Start at T1 if you have only an interface description. Use T2 once you have the matching source tag. For T3, specify the shipped package, available environment and allowed operations.

## Coordinate the specialists

The parent skill CORE selects from 18 skills in six groups. A role owns an outcome and a skill describes how to produce it. For example, SDK documentation is skill B01 and belongs to specialist A02.

| Group | Handoff |
| --- | --- |
| A · Research | A01 checks product capabilities, A11 compares representative sources and A07 identifies where a developer gets stuck. Deliver a versioned evidence table. |
| B · Engineering | A02 checks the SDK, A03 checks hardware constraints and A04 traces protocol fields. Follow one value from the sensor to the display. |
| C · Writing and teaching | A05 organizes the reading path, A06 writes and localizes it, and A13 develops the exercise. Deliver a sample chapter with an answer key. |
| D · Diagrams and frontend | A08 explains the data flow and unit conversion. A09 checks the page, navigation and interaction. Include a printable explanation. |
| E · Quality | A10 collects check results and reproduction steps. A14 tries the instructions independently. A15 reviews the candidate against the agreed scope. |
| F · Knowledge and delivery | A12 curates evidence and knowledge entries. A00 consolidates the handover, version changes, validation and open questions. |

### Give each specialist a question

Ask A02 what unit `temperature()` returns and A04 what unit the protocol carries. If the answers differ, locate the conversion in the SDK before A06 revises the text. Give A14 only what an ordinary reader will have.

### Keep decisions traceable

Record the source version, location, observation and responsible role together. If two findings disagree, retain both and specify the check that will resolve the disagreement. Settle the unit before finalizing the code and figure.

> A00 schedules work within the task permissions and host concurrency limits. Roles can work in sequence. Record who took part and which checks were independent or self-reviewed.

## S1 · Create a lab exercise

The first goal for a new learner is to explain one reading. Establish a known input, a small action the learner can run and a clear sign of success before expanding the tutorial.

> $axiomworks Use S1, II, T1 and W5 to create a simulated Mica A lab. Students know how to run Python and are new to sensors. Draft one lesson and its answer key. Wait for the teacher to confirm units and error cases before expanding it.

### Define the input and outcome

Mica A supplies 235 in tenths of a degree Celsius. For this lesson, add two simulated inputs. Use `None` to represent a timeout and zero for a valid zero reading. Ask students to explain the difference. Both extra inputs belong to this classroom exercise.

### Have students run the example

Run each line in a terminal. The first shows a normal reading, the second simulates a timeout and the third checks zero. All three use only built-in Python features.

```sh
python -c "x=235; print('timeout' if x is None else x / 10)"
python -c "x=None; print('timeout' if x is None else x / 10)"
python -c "x=0; print('timeout' if x is None else x / 10)"
```

| Input | Expected output | What the learner should explain |
| --- | --- | --- |
| 235 | 23.5 | Dividing by 10 converts the raw value to degrees Celsius. |
| None | timeout | A reading is missing. Check the input and retry. |
| 0 | 0.0 | Zero degrees is valid data and belongs in the record. |

### Check understanding

Ask students to replace the input with 181, predict 18.1 and verify it. Ask why the example checks `x is None`. If zero also triggers a timeout, compare a missing reading with a zero reading and revisit the input contract.

> These commands exercise conversion and branching with sample inputs. For a physical sensor, document the model, firmware, connection and results of authorized tests separately.

## S2 · Extend a product family

Start with the Mica A lab and add Mica B, which returns degrees Celsius directly. Compare versions before deciding what instructions can be shared.

> $axiomworks Use S2, II, T2 and W3 to extend the Mica family. Compare the two revisions and their source. Start with a differences table, shared steps and a first reading for each model. Preserve the original entry point for A.

### Trace both data paths

| Check | Mica A | Mica B |
| --- | --- | --- |
| Reading API | `temperature()` returns an integer. | `temperature(unit="C")` returns a float. |
| Sample input | 235 | 23.5 |
| Conversion | Divide a valid reading by 10. | Display a valid reading directly. |
| Display | 23.5 °C | 23.5 °C |
| Unit options | One tick equals 0.1 °C. | C and F are valid. Other units raise ValueError. |

### Let the reader select the model first

Let the reader choose a version before copying its example. Run the following commands at the repository root. The first compares the signatures of `Sensor.temperature`. The second calls the two simulated classes.

```sh
python tools/aw.py sdk examples/mica/after --old examples/mica/before --docs examples/mica/guide.md
python examples/mica/verify.py
```

### Preserve old and new entry points

Expect `A = 23.5 C, B = 23.5 C`. Check the original A address and images. Test B navigation, copied examples and language variants. Label any diagram that divides by 10 as specific to A.

> Record A and B as separate acceptance cases. Keep both raw values and the conversion steps even when the final temperature matches. This makes a second conversion easier to spot.

## S3 · Correct an existing chapter

A reader reports that the Mica B tutorial shows 2.35 °C. Reproduce the result, then trace the tutorial, SDK and protocol. Keep edits within the affected section.

> $sdk-documentation-expert Check the return value, units and errors of temperature() in examples/mica/after/mica.py. Review only the first reading. Show the original text, evidence, proposed correction and retest.

### Reproduce with the smallest input

```sh
python -c "print(23.5 / 10)"
python -c "print(23.5)"
```

The first line reproduces 2.35. The second shows the expected 23.5. Inspect `examples/mica/after/mica.py`. With unit C, the B implementation returns 23.5. This explains why the second conversion in the tutorial should be removed.

### Write a testable issue

| Field | Mica B example |
| --- | --- |
| Location | Quickstart / First reading / Step 2. The original text says “Divide the reading by 10.” |
| Evidence | `Sensor.temperature` accepts the keyword argument unit. Revision B returns degrees Celsius or Fahrenheit and defaults to C. |
| Proposed edit | Use `sensor.temperature(unit="C")` and display the returned value directly in °C. |
| Regression | Expect 23.5 for C and 74.3 for F on B. An unknown unit raises ValueError. On A, 235 still gives 23.5. |

### Check related locations

Ask A14 to start at model selection. Check the example, captions, copied text and exercise answers. If another language, shared image or chapter repeats the old wording, record its path and impact. Make changes within the authorized scope.

> If you have only sample input and output, keep the SDK conversion as an open question. Preserve the original reproduction and revisit the claim once the right code or package is available.

## Explain the same action visually

Show where the data starts, what happens to it and what the reader should see. Keep the numbers and steps available in print as well as on screen.

### Match the visual to the reader's question

| Level | Reader's question | Mica example |
| --- | --- | --- |
| V1 | Which unit is this? | Label the reading with °C and the model. |
| V2 | Where does conversion happen? | Draw the sensor, SDK and display with their interface boundaries. |
| V3 | In what order do events occur? | Animate the request, response, timeout and retry. |
| V4 | What changes when I switch models? | Let readers switch A and B and inspect raw and final values. |
| V5 | What happens if sampling stops? | Simulate a gap and declare the sampling interval and assumptions. |

### Keep localizations in step

Use the same example revision, inputs and acceptance table in both languages. Preserve `temperature()`, `unit`, paths, capitalization and actual error messages. Explain the units in the idiom of each language.

| Topic | Source text | Localized text |
| --- | --- | --- |
| A | Divide the raw value by 10. | 原始值除以 10。 |
| B | Display the returned temperature. | 直接显示返回的温度。 |
| Unit error | Choose Celsius or Fahrenheit. | 请选择摄氏或华氏温度。 |

### Check the page readers will use

Inspect the table headers and line breaks on a narrow screen. Switch models using the keyboard and copy each example. Print a page and cover the interactive area. Can another reader decide from the text whether B needs conversion? If the answer is unclear, put the model and unit beside the step.

## Review a built documentation site

Practice with the Reed teaching board site in `examples/site`. It contains two HTML pages under the deployment prefix `/field/`. Follow the link from board selection to the parts list and check the adapter for RD-B.

### Check the input and output

```sh
python tools/aw.py audit examples/site --base /field/ --output output/check.json
python tools/aw.py review output/check.json --output output/check.html
```

Expect two pages, two internal links and zero issues. To check your own site, replace the build directory and deployment prefix. Use `--report-id reed` for a stable project ID and `--revision r2` for a particular round.

| Audit exit code | Next step |
| --- | --- |
| 0 | Static checks completed. Generate the review page and add reader and interface checks. |
| 1 | The report contains issues. Run the second command to inspect each location and rule. |
| 2 | Check the directory, HTML encoding and output path. Retry the first command and confirm a fresh report was created. |

### Turn a finding into a testable claim

Compare the home page link `/field/parts.html#board-b` with the target heading ID. If they differ, fix the source, rebuild and repeat the audit. Compare the adapter on the page with the output below.

```sh
python examples/reed/lookup.py RD-B
```

### Record the manual checks

Expect `RD-B / J2 / Bridge-2 / Plus`. Use a preview served under the specified prefix. Follow the link and check its scroll position, connector and adapter. Keep the JSON, HTML, build revision and retest screenshots.

> To practice immediately, open `output/demo/review.html`. Use the built site and its own reports for a project review. Choose a fresh output name for each round to retain the history.

## Annotate and export decisions

Open output/demo/review.html and check that the sample is Kestrel sensor SDK 0.9.2. The scores and issues are teaching data. Start with the blocker that affects first use.

### Work through one issue

Select the blockers metric (阻断问题) to filter P0 and P1. Open KST-101 and inspect line 42 of the quickstart, the version evidence and the suggestion. Version 0.9.2 moved callbacks to the channel object. Choose the option for further verification (需验证) and record the retest conditions in the note.

> Ask A02 to check channel.onData(reader) against the 0.9.2 headers and the historical example against 0.8.4. Attach the build result and environment for each case.

### Read score and coverage together

The review has 12 dimensions. Verified dimensions contribute their weighted scores. Coverage divides verified weight by applicable weight. Use the demo to check the values below.

| Metric | Result | How to read it |
| --- | --- | --- |
| Verified score | 76.74 | Divide the weighted total of 6907 by the verified weight of 90. |
| Coverage | 90% | Applicable weight is 100. Q09 and Q12 await verification. |
| Issues | 5 | One P1, three P2 and one P3. Retest the P1 first. |

Explain each dimension marked `na` and deduct its weight from the applicable total. For KST-102, the counter rises from 121 to 159 in two seconds. That yields 19 Hz observed against a 20 Hz target in the configuration reply.

### Return decisions to the author

Export decisions (导出决策) as JSON. In the new review page, import the file (导入决策) and check how many records will be overwritten, skipped or marked for retesting. The report ID must match. Recheck the evidence before choosing a decision when the revision or evidence changes.

Marking an issue resolved records a decision. To update the blocker count, correct the material, retest and generate a fresh page from a new report.

## Retest and accept the delivery

For each correction, rerun the original case, an affected shared path and a previously working path. Leave enough detail for the next reviewer to reproduce the result.

### Attach evidence to each result

The table defines acceptance cases for Mica. During testing, add the observed value, environment, evidence location and outcome to each row. Mark any case still awaiting execution.

| Entry point | Input and expectation | Evidence to keep |
| --- | --- | --- |
| First reading on B | 23.5 gives 23.5 °C | Output and guide section for that revision |
| Original A guide | 235 gives 23.5 °C | Historical entry point and sample output |
| Fahrenheit on B | F gives 74.3 °F | Function call and display unit |
| Unknown unit on B | K raises ValueError | Error details and retry procedure |
| Two languages | Switching languages preserves the model | Both addresses, captions and copied text |

### Organize a reader test and final review

Give A14 a fresh task and only the materials available to the target reader. Record the first hesitation, actual input and feedback. A15 reviews the agreed scope, changes, open issues and validation records. If one person performs a self-review, identify it as such in the record.

```sh
python tools/aw.py verify
```

This checks the AxiomWorks repository. Retest the original problem separately and record device test conditions. For an API example, replay completed, failed and pending tasks.

```sh
python examples/orbit/replay.py
```

Task a has demo.csv ready. Task b failed because a column is unavailable. Keep the ID for pending task c and check again later.

### Hand over to the next colleague

Summarize the version, models, delivered files, test environment, open questions and recovery procedure on one page. Confirm authorization, destination and version before publication. After delivery, verify the files and revision from the reader's entry point.

## Maintain a knowledge base

Link each reusable engineering conclusion to the delivery that established it. When a similar question comes up, check whether the existing conclusion covers the new model and version.

### Start with a local proposal

Record the project, scope, baseline revision, decisions, evidence, issues and deliverables. Use `assets/project.json` in the parent skill directory as a starting point. The default knowledge mode is `proposal`. Let the owner review proposed additions and revisions.

| Entry field | Mica example |
| --- | --- |
| Title and scope | Mica B / First reading units / Teaching example, revision 2 |
| Conclusion | B returns degrees Celsius. A needs conversion from the raw value. |
| Evidence | Interface contract, source revision, sample input and observation. Identify simulated results. |
| Review trigger | Recheck when the SDK changes the return type, units or missing value convention. |
| Ownership | A12 curates the entry. The interface owner confirms it and sets a review date. |

### Connect SiYuan if needed

Prepare a proposal with `$siyuan-technical-knowledge`. Run the command below to see `preview` and `offline` in the result. An authorized operator enables live access and confirms the notebook, path, visibility and latest revision.

```sh
python tools/aw.py siyuan demo
```

Keep a stable `--key`. Save the previous content and use `--apply` only after authorization and preview. Read back the text, references and version. Keep the block ID and `fingerprint` for the next `--expect` check. If interrupted, check what took effect before retrying.

### Resolve a conflicting revision

If someone edited the entry after you drafted it, compare and merge the latest changes first. Keep the older model's conclusion and label the range of the new one. To withdraw a change, restore the saved revision and verify it by reading it back. Confirm the audience and authorization separately for public release.

## Update, roll back or remove

Identify the target home and whether you manage skills, roles or both. Use the same target and group options as the original installation.

### Check before upgrading

Open the source directory for the version you want. The example below updates the sandbox. Inspect the plan before running the upgrade. For a personal installation, omit `--home .local/sandbox` on every line.

```sh
python installer/install.py status --home .local/sandbox
python installer/install.py plan --home .local/sandbox
python installer/install.py upgrade --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

If local files changed, back them up and compare the differences first. After upgrading, repeat a familiar example in a fresh task. Record the installed version and the counts of skills and roles.

### Restore a previous installation

```sh
python installer/install.py rollback --home .local/sandbox
```

Each selected group needs a previous installation to restore. An upgrade with the same version and identical content creates no new snapshot. If only the roles changed, add `--only agents`. Check `status` to confirm the result.

### Remove an installation

```sh
python installer/install.py uninstall --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

To update the plugin, refresh its local source in Codex and reinstall it. To remove the plugin and the separately installed roles, use the commands below in order.

```sh
codex plugin remove axiomworks@axiomworks-local
python installer/install.py uninstall --only agents
```

For plugin roles, also use `--only agents` with status, upgrade and rollback. Open a new task after maintenance so Codex can load the available skills and roles.

## Troubleshoot and rebuild

Keep the command, working directory, version, error text and smallest input that reproduces a problem. Change one condition at a time and compare the result with the original.

| Symptom | Check and recovery |
| --- | --- |
| Cannot find aw.py | Return to the source root containing `VERSION` and `tools/`. Check `python --version` and repeat `doctor`. |
| Skill missing in a new task | Check the target with `status`. A sandbox is a rehearsal. Open a new task after personal installation. For plugins, check the local source and enabled state. |
| Plan misses the request | Specify `--scenario`, `--scope` and `--mode`. Add `--json` to inspect the proposed roles and limits. |
| Installation conflict | `occupied` indicates an existing item, `modified` a local change and `missing` an absent file. Preserve existing work and check the target before resolving the conflict. |
| Import fails | Select the decision JSON exported by the page and check the report ID. Filter for retests after importing across revisions. |
| Page reports temporary storage | Export decisions before closing the page. Open the same report and try importing the file to check the record count. |

### Recover an interrupted installation

When the installer reports an interruption, run recovery against the original target and check the status. This example targets the sandbox.

```sh
python installer/install.py recover --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

### Rebuild the guides

Edit `docs/guide.zh-CN.md` and `docs/guide.en.md`. PDF production additionally requires ReportLab 4 and embeddable fonts. The builder checks Windows fonts by default. Use `--help` to select fonts on another system. Both guides go to `docs/manuals/`.

```sh
python tools/build_manuals.py --help
python tools/build_manuals.py
```
