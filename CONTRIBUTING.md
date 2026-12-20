# Contributing to AxiomWorks

Start from a small, reproducible user task. Describe the input, version, expected observation, actual observation and a way to repeat it. Use original fixtures and relative paths. Keep personal workspaces, private manuals, credentials and internal screenshots outside the change.

## Change a skill

- Give the workflow a distinct trigger. Put the outcome and decision criteria in SKILL.md, conditional procedures in references and reusable output material in assets.
- Verify links from the skill's own directory. Each specialist must still work independently after extraction.
- For role changes edit the catalog under `plugins/axiomworks/skills/axiomworks/references`, run `python tools/sync_roles.py`, then inspect generated profile changes.
- For an interface change, exercise a normal input, a meaningful negative case and one supported older input. Save representative anonymized evidence. Keep README language commands aligned.
- Run `python tools/aw.py verify`. See [release preparation](distribution/README.md) for the optional host probe, packaging and install rehearsal.

The runtime uses Python 3.11 or newer. Development-only dependencies for manuals, branding and Codex validation are documented in the corresponding tools and guides. Changes to UI controls require a keyboard, narrow-screen and offline walkthrough.

## Scope

This copy is prepared for local review. The owner selects the license and public release scope before any external distribution. Keep third-party content under its own documented terms.
