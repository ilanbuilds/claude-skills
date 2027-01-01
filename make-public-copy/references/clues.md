# Where personal clues hide

Work through these against the original. For each hit, ask: would this tell a stranger where someone lives, banks, works, shops or gets care, who they know, or how to reach them or their private systems?

| Where | What turns up |
|---|---|
| Rule and lookup lists | Real merchants, clients, doctors, schools. Often written from the person's own records, so the list *is* their life |
| Tests and fixtures | Towns, real account names, copied log lines, IDs worked out from real values |
| Comments and docstrings | "Chase does this", "for Dr. Lee's office", names, ticket links, example commands with real file names |
| Defaults and settings | Time zone, server region, currency, home folder paths, usernames, ports for private machines |
| Config files | `package.json` author, `pyproject` authors, `.idea`, `.vscode`, deployment project names, internal addresses |
| Example values | Phone numbers, street addresses, "realistic" totals copied from real ones |
| Made-up data | Sample data modeled on the real person: same car, same loan, same rent |
| Notebooks | Saved outputs hold real rows and totals even when the code is clean |
| Images and PDFs | Screenshots of real data; hidden details such as location, device and author |
| Git history | Deleted keys and data files, commit messages, author names and emails |
| Private site addresses | In tests, READMEs and allowed-address lists. Publishing one invites attacks |
| Assistant files | `CLAUDE.md`, prompts, plans and notes often describe the person directly |
| Other people | A partner, clients, coworkers and children didn't agree to be published |

Small clues add up. A gym, a county park and a credit union can place someone in one neighborhood, though none is a secret alone.

For work projects, also ask who owns the code. An employer or client may, and then it isn't the user's to publish. Raise this before building.
