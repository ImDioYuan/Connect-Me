![Connect-Me](docs/cover.svg)

[简体中文](README.md) · **English**

# The more you talk, the better it understands you.

**Connect-Me** is an AI skill for Codex and Claude Code. Show your AI how you like to work, tackle the day together, and look back at what’s changed over time.

> **You**　I understood this book, but the moment I closed it, I couldn’t explain it. Can you just listen for a bit? I’m not looking for tips yet.
>
> **AI**　I’m listening. What happened when you closed the book?
>
> **You**　I kept trying to remember the exact words. Can I try explaining it now? Wait until I say “I’m done” before giving feedback.
>
> **AI**　Take your time. I’ll wait until you’re done.

You can leave it there. If you want the same kind of help next time, save a single preference in your own words. **You choose what to keep, where it goes, and when your AI can read it again.**

## Try it in chat

1. On GitHub, choose **Code → Download ZIP**. Unzip it and find [skills/connect-me](skills/connect-me). If you have the standalone `Connect-Me.zip`, use the `connect-me` folder inside it.
2. In Codex or Claude Code, open the folder containing [SKILL.md](skills/connect-me/SKILL.md). Keep the skill folder intact and separate from your personal notes.
3. Paste the prompt below. You can try it without installing the skill, sharing personal details, or using Obsidian.

```text
Read SKILL.md here and try Connect-Me with me in English.
Imagine I just finished a book. This weekend I’d like to
explain one idea from it without looking at my notes.
Listen first. Wait for “I’m done,” then give me one tip.
Keep this in chat. Don’t read personal notes or write files.
```

## How one sentence can change the next conversation

Here’s how the fictional reading exercise might play out over a few weeks.

**Today · Keep one sentence**

> **You**　Let’s practice this way next time, too.
>
> **AI**　I could save one line in the preferences note you chose. “When I practice explaining an idea, wait for ‘I’m done’ before giving feedback.” It would apply only to these practice sessions. Save it as written, edit it, or use it just this once?
>
> **You**　Save it as written. Leave out the chat transcript.

**Next time · Pick up where you left off**

> **You**　You can read the practice entry in my preferences note today. Help me explain this chapter.
>
> **AI**　Last time you wanted me to wait until you finished. Same today? If so, close the book and try one idea in your own words.

**A few weeks later · See what changed**

> **You**　The first time, I read from my script. Last week I could explain the idea, but had to look up an example. Today I started with a story about grocery shopping and made it through without opening the book.
>
> **AI**　First you got the idea across on your own. Today you found your own example, too. Would starting with an everyday example work for a different book? That’s worth trying next time.

Try the same approach with something on your plate.

| What you’re working on | Try saying |
| --- | --- |
| Planning the day | I have half an hour left. I’ll paste my list. Help me pick one thing I can finish and tell me where to start. |
| Building knowledge | Turn my explanation into a short concept note. Separate the idea, the example, and what I’m still unsure about. Show me a draft first. |
| Reviewing the week | Compare the project updates I chose with last week’s goals. What’s done? What’s unclear? Help me choose one focus for next week. |

## Pick up in a fresh chat

Connect-Me uses plain Markdown notes for continuity. **It doesn’t automatically remember past chats.** In a new conversation, name the note your AI may consult or paste the relevant line. You can say “Skip that today” or “Let’s change how this is worded.”

| Starting point | What to do |
| --- | --- |
| Just chatting | Start talking. If you like, ask for a one-line prompt to paste next time. Leave it in the chat. |
| Existing notes | List only the folder names you want to share. Ask for a suggested fit first. Keep your setup and files in place. Skip the new-folder script. |
| Starting fresh | Choose a new local folder that doesn’t exist yet, outside the skill and any existing notes. Preview the location, features, and files before approving creation. Open `从这里开始.md` (“Start here”) in any text editor. |

A new folder includes an inbox and weekly reviews. Projects, study notes, journals, and a personal profile are optional. The profile is off by default. The included guides, templates, and default filenames are in Chinese. Automated setup and checks require Python 3.9 or later. [Manual setup](skills/connect-me/references/tools.md) is also available.

> **Privacy**　Connect-Me provides no cloud sync. Your AI provider may process material the assistant reads. Limit the folders your tools can access and keep private material outside that scope. [Permissions and preferences](skills/connect-me/references/profile.md)

## Use it from other conversations

Optional. Copy the entire `connect-me` folder to your tool’s personal skills directory. If that name already exists, stop before overwriting it. Check for the file below after copying. The `~` stands for your home directory.

| Tool and official guide | Check for this file | Try in a new chat |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/connect-me/SKILL.md` | `$connect-me Let’s talk about my week.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/connect-me/SKILL.md` | `/connect-me Help me pick a first step.` |

The project is called **Connect-Me**. The skill identifier, invocation, and installation folder use lowercase `connect-me`. If the skill doesn’t appear, check for an extra nested folder, or open the skill folder directly as described above.

[Quick start](skills/connect-me/START.txt) · [Daily workflows](skills/connect-me/references/work.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
