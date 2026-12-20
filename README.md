![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

**English** · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks helps Codex turn source code, hardware specifications and classroom exercises into instructions a reader can follow and a reviewer can check. Use it for software, robotics, teaching materials, APIs and SDKs.

This local development build runs from the `axiomworks` source tree. The offline examples require Python 3.11+ and its standard library. You can run them without an account or credentials.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## Try it in the repository

Run the following commands from the repository root. The example uses a fictional sensor SDK.

```sh
python tools/aw.py doctor
python tools/aw.py plan "Check the first sample reading in the SDK quickstart" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` inspects the environment. `plan` creates a local work plan for one chapter. To carry out the work, give the plan and inputs to Codex. Open `output/demo/review.html` after `demo` and run `verify` for the repository checks.

`demo` always reads [the Kestrel report](examples/review.json). Select an issue, add a note and click **Export decisions** (导出决策) to save a JSON file.

![Offline review, Chinese interface](assets/review.png)

**Local examples** · [Rate lab](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [Bilingual component sample](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [Maintainer guide](CONTRIBUTING.md)

## Choose a starting point

| Scenario | Example request in a new Codex task |
| --- | --- |
| **S1** Create | `$axiomworks Draft a lesson from the simulated sensor specification. Include one expected reading and a failed connection exercise.` |
| **S2** Extend a product family | `$axiomworks Compare the two mock board revisions. Keep shared steps together and document the adapter required for revision B.` |
| **S3** Improve existing work | `$axiomworks Check the quickstart against the SDK source. Limit edits to the first reading and show the evidence for each correction.` |

For a single SDK task, call `$sdk-documentation-expert Check the sample imports and return type against the supplied tagged source. Flag untested steps.`

| Control | Choices |
| --- | --- |
| Collaboration | **I** co-create · **II** review at milestones · **III** delegate within the agreed scope |
| Research | **A** as needed · **B** representative sources · **C** in depth |
| Technical evidence | **T1** documents · **T2** source code · **T3** deliverables and authorized validation |
| Writing | **W1** format · **W2** polish · **W3** add detail · **W4** restructure · **W5** research and develop afresh |
| Visuals | **V1** annotations · **V2** engineering drawings · **V3** animation · **V4** interaction · **V5** simulation |

## How work moves through the team

The parent skill `$axiomworks` (CORE) selects from 18 specialist skills in six groups. The 16 roles consist of coordinator A00 and specialists A01-A15. A14 reads as the intended audience and A15 conducts the final review. The host determines how many roles can run concurrently.

| Group | Typical result |
| --- | --- |
| A · Research | A source list tied to versions and claims |
| B · Engineering | Verified signatures, interfaces and hardware constraints |
| C · Writing and teaching | Instructions, exercises and expected results |
| D · Diagrams and frontend | Annotated diagrams or an interactive explanation |
| E · Quality | A reader walkthrough and a list of issues to retest |
| F · Knowledge, delivery and reporting | An approved package, change summary and record for the knowledge base |

## Install in Codex

### Rehearse in a sandbox

Review the proposed paths, install into a separate directory and check the result.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

A complete standalone installation shows both groups and zero conflicts.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

Test the following operations individually. Rollback requires a previous version to restore. Repeating `upgrade` with the same version and contents creates no new rollback point.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### Personal installation

Omitting `--home` targets the current user's home directory. The default installation places 19 skills in `~/.agents/skills/` and 15 specialist roles in `~/.codex/agents/`. Check the plan before installing.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### Local plugin option

Choose one installation method for the skills. In a Codex CLI with plugin support, register the catalog from [the local marketplace](.agents/plugins/marketplace.json), install the plugin and add the roles separately.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

For standalone skills, call `$axiomworks` or `$sdk-documentation-expert`. For the plugin, find **AxiomWorks** in the picker or use `$axiomworks:axiomworks` and `$axiomworks:sdk-documentation-expert`.

## Start your first task

Open a new Codex task. Specify the input paths, product version, audience, permitted changes and a verifiable result. This example uses the standalone skill.

> $axiomworks Compare the two versions in examples/mica/request.md. Show why the first reading differs by a factor of ten and give me one command to verify the correction.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## Accept and archive the result

1. Ask A14 to follow the steps from a clean start. Record the expected and observed result, environment and evidence for each check.
2. Ask A15 to review version conflicts and open issues. After corrections, rerun the affected examples and `python tools/aw.py verify`. A local rehearsal covers only the supplied fixtures. Record physical device tests separately.
3. Keep the reviewed files, sources, test record and revision together. SiYuan is optional. A designated operator enables live access and confirms the target, authorization and readback before closing the record. Obtain authorization for writes and publication.

## Maintain the installation

Run `status` before making changes. To update, open the desired source version, inspect `plan` and choose `upgrade`. To recover a previous installation, choose `rollback`. Use `uninstall` to remove it. Run only the command you need.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

After each change, check `status` and open a new Codex task. To update the plugin, refresh the local source in Codex and reinstall it. To remove it, run `codex plugin remove axiomworks@axiomworks-local`. Use `--only agents` when managing its separately installed roles.
