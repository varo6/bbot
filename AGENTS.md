# Working on bbot

Read `docs/architecture.md` first. It is the contract between modules.

- bbot is written in [Blood](https://github.com/anomalyco/blood) 0.0.23. The language is new and changes fast, so do not write it from memory: read `~/.blood/toolchains/v0.0.23/share/skill/SKILL.md`, then use `blood guide TOPIC` and `blood map --sig`.
- Look for examples only in Blood's own repositories: `anomalyco/blood`, `anomalyco/blood-watch`, `anomalyco/thorn` and `anomalyco/casket`.
- Edit, then run `blood test`. It builds and tests only what your edit reaches, from the store in `~/.cache/blood`, so do not delete that. Finish with `blood check` and `blood lint`.
- Pure logic goes in `core`, which has no host access. `app` stays a thin shell around it.
- Parse outside data once, at the edge, into the types in `core`. Do not check it again inside.
- State machines get an exhaustive `verify` model. Parsers and formatters get property tests, including one that feeds them arbitrary bytes.
- Never trap on outside data: no `v[i]`, unchecked arithmetic or string slicing on input you did not validate.
- Comments say why, not what. No dead code and no speculative options.
- Never print or log the bot token or a plugin secret.
- Commit messages follow `type(scope): subject` and describe the change only.
