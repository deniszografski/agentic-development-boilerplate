# Book catalog

Books that skills in this repo **depend on**. Skills encode paraphrased
principles plus a chapter or topic map. They never contain book text. No PDFs,
excerpts or exercises are stored in this repository. Buy or borrow the books, or
read them where the author publishes them.

| Book | Author(s) | Edition / ISBN-13 | Skill | Primary workflow role |
|------|-----------|-------------------|-------|-----------------------|
| *Clean Code: A Handbook of Agile Software Craftsmanship* | Robert C. Martin | 1st ed., Prentice Hall, 2008 · 978-0-13-235088-4 | [`clean-code`](../../skills/shared/clean-code/SKILL.md) | Implementer; Verifier (review lens) |
| *Clean Architecture: A Craftsman's Guide to Software Structure and Design* | Robert C. Martin | 1st ed., Prentice Hall (Pearson), 2017 · 978-0-13-449416-6 | [`clean-architecture`](../../skills/shared/clean-architecture/SKILL.md) | Planner / Architect |
| *The Pragmatic Programmer: Your Journey to Mastery* | David Thomas, Andrew Hunt | 20th Anniversary (2nd) ed., Addison-Wesley, 2019 · 978-0-13-595705-9 | [`pragmatic-programmer`](../../skills/shared/pragmatic-programmer/SKILL.md) | All roles (lightly) |
| *Eloquent JavaScript: A Modern Introduction to Programming* | Marijn Haverbeke | 4th ed., No Starch Press, 2024 · 978-1-7185-0410-3 · free online at <https://eloquentjavascript.net/> (text CC BY-NC 3.0; code MIT) | [`javascript-eloquent`](../../skills/web/javascript-eloquent/SKILL.md) | Implementer; Verifier |

## Adding a book

1. Add a row here: title, author, edition, ISBN or official URL, skill, role.
2. Create a thin skill under `skills/shared/<book-skill>/` (or the platform
   folder). Include when-to-load triggers, a paraphrased principle checklist, and
   a chapter or topic map. Set `metadata.kind: book-skill`.
3. Add at most one line to `AGENTS.md`'s routing table. Never paste summaries into
   always-on rules.
4. Run `python3 scripts/sync.py && python3 scripts/validate.py`.
