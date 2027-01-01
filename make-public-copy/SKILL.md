---
name: make-public-copy
description: Turn a private or personal project into a separate, privacy-safe public copy with a fresh history, made-up data and a runnable demo, then publish it to GitHub once approved. Use this whenever the user wants to share, open-source, publish, upload or show off a project that began as something personal or for work, e.g. "make a safe version of this for GitHub", "strip my info out of this", "can I put this on my resume", "clean this up so I can post it", "make this repo public", or asks whether a project is safe to share. Use it even if they only mention GitHub or a portfolio and don't mention privacy, because the original almost always holds personal clues beyond passwords.
---

# Make a public copy

Publishing can't be fully undone: people and bots copy public code within minutes. So the private project is never published or modified. You build a second project beside it, and only things you've checked go in.

Passwords are the easy part. What usually leaks is the ordinary stuff: a rule list naming the shops someone uses, a town in a test, a client's name in a comment, a time zone, a photo's location. Read for *what a stranger could learn about this person or the people around them*, not just for secrets.

## 1. Survey the original, read-only

List what's tracked, ignored and in history. Read the code, tests, comments, config and docs, since clues hide in all of them. `references/clues.md` lists where to look; read it before you start.

Data files, `.env` files and databases hold the user's real life. Get what you need from them with code that prints counts and names of settings, not contents. Whatever you print is in the conversation and can't be taken back out.

If a live key was ever committed, tell the user to replace it. Leaving it out of the copy doesn't make the key safe.

Then tell the user, briefly: what's already clean, what must come out and why, and what you'll build. Settle anything only they can answer, such as whether people mentioned in the story are happy with that. If they've already told you to go ahead, state your choices and continue.

## 2. Build the copy

Make a new folder beside the original (not inside it) with `git init`, so no old history comes along. Copy in an explicit list of files you've read, rather than copying everything and deleting. A file you forgot is then missing, not leaked.

- **Replace, don't blank out.** Swap real merchants, clients, places and people for invented ones that keep the code meaningful. Household names (Netflix, Amazon) are fine when they don't reveal anything. Change matching tests and fixtures too, and recompute any values derived from them.
- **Leave out** old prototypes, personal scripts, real data, notebook outputs, editor and assistant settings, and links to the user's private deployment.
- **Leave other people's copyright notices in place.** If the code names an employer or client as its owner, removing that line doesn't change who owns it and can make things worse. Keep the notice, point it out as the one place the name remains, and let the owner say what it should become. Don't add an open-source license for them.
- **Keep it honest.** The copy should still do what the original does. If you remove a feature, say so.

If the project has something to look at or run, make it work with made-up data and no accounts, keys or database, so a visitor can try it with one or two commands. Generate the data from an invented person or company; never shuffle or scale real records, since patterns survive that. If the code also has a real mode, the demo setting must be unable to open real data: for example, demo mode only turns on when no database is connected.

Write a README for someone who has never seen it: what it does, how to try it, how it works, the decisions worth noticing, how to test it. State that the data is made up. If AI wrote much of the code, say so plainly along with what the user decided; employers ask, and it's a better story than being caught out.

## 3. Check it

Two scripts are bundled. Both need only Python 3.

**Set up the private words.** Collect the user's names, usernames, emails, employer, private site addresses, setting values, and every real name you replaced in step 2. Write them with code, one per line, to `~/.config/make-public-copy/<project>.words` (file mode 600). Keep the list outside the copy: it's a list of exactly what must not leak. Don't print it.

```bash
cp <this skill>/scripts/check_private.py <copy>/scripts/
cd <copy> && python3 scripts/check_private.py --words ~/.config/make-public-copy/<project>.words
```

It covers files, the whole git history, commit emails, hidden photo details and notebook outputs. Fix what it finds at the source. Data files that are truly made up can be approved by listing them in `.private-check-allow`.

**Look for echoes of real data.** This catches what nobody thought to put on the list:

```bash
python3 <this skill>/scripts/find_echoes.py --real <original data files> --public <copy>
```

It prints only words that already appear in the copy, so its output is safe to read. Judge each one: ordinary words are fine, a shop or surname isn't.

**Prove the check works** by planting a fake key and one private word, confirming it fails, then removing them. A check that has never failed proves nothing.

**Run it as a hook** so later changes are covered too: add `.githooks/pre-commit` and `.githooks/pre-push` that run the check with `--strict`, and set `git config core.hooksPath .githooks`.

Finally, run the project's own tests and the demo from the copy, following your README exactly. Then read the README and scan the file list once more as a stranger would. The scripts can't judge a hint; you can.

## 4. Show the user, then ask

Before the first commit, set the commit identity for this folder only: `git config user.email` to GitHub's private address, `<id>+<login>@users.noreply.github.com` (`gh api user` gives both). If GitHub isn't connected yet, use `author@example.com` and amend it later; an invented `@users.noreply.github.com` address can belong to a real stranger, who would then be shown as the author. The machine's default identity often carries a real name or email.

Tell the user in plain words what will be public: the kinds of files, the username and commit name shown, what was removed or replaced, and what the checks found. Mention the username if it would look odd on a resume, because it's easiest to change before anything is linked to it.

Then ask, and wait. Publishing needs a clear yes at this point, even if they asked for it at the start, because now they can see what it is. Sign-ins and passwords are theirs to enter.

## 5. Publish and verify

```bash
gh repo create <login>/<name> --public --source . --remote origin --push --description "..."
```

Then act as a stranger: clone it without credentials into a temporary folder, run the check on the clone, confirm it matches your version, and follow the README. If you also deploy a demo, make it a new project with no connection to the private one, and confirm the private site is still locked.

Report the link, what you verified, and anything you couldn't check. Later changes go through the same check and need their own yes.
