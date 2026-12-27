# Agent guidance

Always use the canonical domain terminology defined in `docs/DOMAIN_GLOSSARY.md`.
New features, models, serializers, views, services, tests, components, API fields
and user-facing text must follow this vocabulary. Deprecated terminology is
permitted only where necessary for historical migrations or explicitly maintained
backwards compatibility.

Follow `docs/ARCHITECTURE.md` for where code goes and `Package-layout.md` when
adding a package. Write the test first, and reuse code rather than duplicate it.

Agents read only this file, so a skill or guide counts only when it is linked
here. To review a pull request, follow
[the PR review skill](.claude/skills/pr-review/SKILL.md).
