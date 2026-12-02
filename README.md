# meta-ad-hygiene

What to check on every ad before it goes live: Advantage+ AI creative features off, partnership ads, music, and what to do when many ads are rejected at once. Includes a checker script.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/meta-ad-hygiene ~/.claude/skills/meta-ad-hygiene
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Needs

- Python 3 (standard library only) for the feature check.
- A Meta Marketing API access token in the env var `META_ACCESS_TOKEN` with `ads_read` (the script only reads). Set `META_API_VERSION` to a current version; the script falls back to `v21.0`.
- Ads Manager in a browser for the manual steps (partnership ads, music, placement media).

## First run

```bash
cd ~/.claude/skills/meta-ad-hygiene
python3 scripts/check_ai_features.py --help
```

You should see the three modes: `--ads`, `--adset` and `--spec-from`. With your token set, run `--ads <ad id>` on one live ad: each ad prints "OK, all off" or the list of AI features still on, and the script exits with code 1 if any are on. In Claude Code, say "check that every Advantage+ creative feature is off on these ads".

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.

## Use with care

Read the rules in SKILL.md before letting Claude change a live ad account. Start with dry runs and check every change it reports. Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
