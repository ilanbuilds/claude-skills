# Claude skills

Skills I use with [Claude Code](https://claude.com/claude-code). A skill is a set of written instructions, sometimes with small tools, that Claude follows when a task calls for it.

## make-public-copy

Turns a private project into a separate copy that's safe to share, with made-up data and a demo that runs.

I wanted to show the finance dashboard my girlfriend and I use without showing our finances. Removing passwords was the easy part. The harder part was everything else that says who you are: the shops in a list of rules, a town in a test, the location hidden in a photo. This skill is that process, written down so it can be repeated.

What it does:

1. Reads the project without opening private data in the conversation
2. Builds a new copy beside it, with a fresh history, and never publishes the original
3. Replaces real people and places with invented ones, so the code still works
4. Checks files, history, photos and notebooks, and looks for words from the real data that slipped through
5. Shows you what will be public and waits for a yes

### Install

```bash
git clone https://github.com/ilanbuilds/claude-skills.git
mkdir -p ~/.claude/skills
cp -R claude-skills/make-public-copy ~/.claude/skills/
```

Then ask Claude Code to "make a safe version of this for GitHub", or type `/make-public-copy`.

### Use the check on its own

It needs Python 3 and Git, and nothing else. Run it inside any project:

```bash
python3 ~/.claude/skills/make-public-copy/scripts/check_private.py --words ~/my-private-words.txt
```

The words file is your own list of names and places that must never appear, one per line. Keep it outside the project. The check says where each problem is without repeating the private text.

### How it was tested

I had Claude prepare three invented projects, each with private details hidden in it, with and without the skill. One run each, so treat this as a first look rather than proof.

| | With the skill | Without it |
|---|---|---|
| Hidden details removed from the public copy | All | All |
| Private records shown in the conversation | None | All of them |
| Keeps checking before later commits and pushes | Yes | No |
| Average time | 98 seconds | 66 seconds |

The public copies came out about equally clean. The difference was in how they got there: without the skill, Claude opened the private files and printed them.

It can't judge everything. Read your own copy as a stranger would before you share it.

## Built with AI

I built these with Claude Code. I decided what they should protect and what they must never do without asking, and Claude wrote the instructions, tools and tests.
