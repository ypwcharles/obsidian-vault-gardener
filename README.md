# obsidian-vault-gardener

An Obsidian skill for auditing and systematically organizing a vault into a structured, linked knowledge base.

## What is included

- `SKILL.md`: the main skill instructions
- `scripts/vault_audit.py`: a standalone audit script that scans Markdown notes and reports link health
- `assets/templates/`: starter templates for MOCs and atomic notes
- `references/`: guidance for taxonomy choices and linking quality

## Features

- Audits a vault for broken links, ambiguous links, orphan notes, duplicate basenames, and hub notes
- Provides a repeatable workflow for taxonomy, MOCs, linking passes, and small-batch refactors
- Includes reusable note templates for MOCs and atomic notes

## Usage

Run the audit script from the skill directory:

```bash
python3 scripts/vault_audit.py --vault "/path/to/vault" --out-md report.md --out-json report.json
```

Or print the Markdown report to stdout:

```bash
python3 scripts/vault_audit.py --vault "/path/to/vault"
```

## Notes for publishing

- Generated audit reports are intentionally ignored by `.gitignore`.
- The script records vault paths and note names in its output, so review generated reports before sharing them.
- Choose and add a license before publishing publicly.
