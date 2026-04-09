# Linking Quality Bar (MOCs + Notes)

Use this as a checklist when adding links or creating MOCs. Prefer **fewer, higher-signal links** over link spam.

## What to link (high signal)

- **Definition / concept** ↔ related concepts (broader/narrower/contrast).
- **Method / playbook** ↔ problems it solves + examples where used.
- **Decision** ↔ rationale + alternatives + consequences.
- **Source / reference** ↔ claims supported + your summary note.
- **Project** ↔ resources, decisions, retrospectives, and core concepts involved.

## What NOT to link (usually)

- Every noun in a paragraph (low information).
- Links that don’t help navigation or understanding.
- Duplicate links to the same target in one note (unless purposeful).

## Minimum bar for a “good” note (linkable)

- Title is unambiguous (avoid “Notes”, “Thoughts”, “Meeting” without context).
- First paragraph contains a 1–3 sentence summary.
- Has at least one outbound link to its MOC or parent context (where it lives).
- Has a small `## See also` (3–8 curated links) when the note is concept-heavy.

## Minimum bar for a “good” MOC (index note)

- States scope: “What is covered / not covered”.
- Provides **paths** (recommended reading order), not just a list.
- Groups links into 3–7 sections with short descriptions.
- Links up (parent MOC) and sideways (related MOCs).

## Suggested minimal properties (optional)

Keep properties few and consistent; don’t turn the vault into a form-filling system.

- `type`: `moc` | `concept` | `project` | `reference` | `meeting` | `person`
- `status`: `seed` | `draft` | `evergreen` | `archived`
- `tags`: keep sparse (0–3) for cross-cutting slices
- `aliases`: for renames and disambiguation

## Disambiguation rules

- If multiple notes share the same basename, prefer explicit links: `[[Folder/Note]]`.
- When renaming, consider keeping a short “redirect note” with only `[[New Title]]` to preserve old links and search habits.
