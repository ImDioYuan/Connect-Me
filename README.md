![Connect-Me](docs/cover.svg)

**English** · [简体中文](README.zh-CN.md)

# A personal knowledge base for your AI.

What would your AI do differently if it knew you better?

**Connect-Me** helps your AI get to know you over time. You choose what’s worth keeping from a conversation, a project, or a decision. This skill for Codex and Claude Code helps you capture what you learned, how you like to work, and what matters to you in plain Markdown notes.

Bring those notes to a new chat and your AI can start a project the way you like to work, draw on a past decision to ask a better question, or draft a reply that sounds like you. Months later, you can look back together at what worked, what changed, and what you want to try next.

## “Should I say yes?”

Imagine a friend asks you to spend Saturday making a pocket guide to your neighborhood. You’re tempted. You give your AI one note from a past project.

> **Your note**　My favorite weekend last year was the one we spent drawing that map. By June I was spending every Sunday checking whether the cafés still opened at nine.
>
> **AI**　You loved making that map together. The weekly upkeep took over your Sundays. If your part ended this weekend, would you say yes?
>
> **You**　In a heartbeat. But my friend mentioned making this a monthly thing.
>
> **AI**　I’d offer to make the first issue together and ask who’ll take the next one. You’d get the Saturday you’re excited about and know what you’re signing up for before it becomes a routine.
>
> **You**　One issue feels right. Let’s make it.

### Get a first draft on the page

You’ve told your AI, *“I think better with a rough draft in front of me.”* So it skips the outline and gives you one page to mark up, using this line from your walking notes.

*“Rain hisses on the glass roof at the station. At the flower market, the tin roof sounds like popcorn.”*

> **Pocket Walks · Issue 01**
>
> **One rainstorm, two soundtracks**
>
> Start under the glass roof at the station. Listen for the hiss. Now walk over to the flower market and stand under the tin awning. Can you hear the popcorn?

### Reply in your own voice

You share two messages **you wrote** to that friend. Your AI notices the lowercase, the playful way you show enthusiasm, and the short, clear way you set limits.

| Your past messages | A draft for this invitation |
| --- | --- |
| “finally, a job for my picnic blanket!” · “sat works, gotta leave by four” | “count me in for issue one! my rain boots have been training for this. who’s taking over after that?” |

This example is fictional. You choose the samples and edit the reply. Connect-Me has no automatic access to your chats and sends nothing on your behalf.

## Try the decision in chat

1. On GitHub, choose **Code → Download ZIP**. Unzip it and find [skills/connect-me](skills/connect-me). If you have the standalone `Connect-Me.zip`, use the `connect-me` folder inside it.
2. Open the folder containing [SKILL.md](skills/connect-me/SKILL.md) in Codex or Claude Code. Keep the folder intact and separate from your notes.
3. Paste this prompt. No installation, personal files, or Obsidian required.

```text
Read SKILL.md here and use Connect-Me in English.
A friend wants to make a neighborhood guide this Saturday.
Should I say yes? Here’s my note from our last project.
“I loved drawing the map together. I got tired of spending
every Sunday checking café hours.”
Ask me one question that could change your advice. Wait for
my answer, then suggest a next step and explain why.
Use only this example. Don’t read my notes or write files.
```

## What else could your AI help with?

| When you’re… | Try asking |
| --- | --- |
| Weighing a big decision | “I’ve been offered a team lead role. My last job taught me how much I miss building things myself. What should I ask to find out if I’d still have time for that?” |
| Learning something new | “Use the card game in my notes to explain why drawing a heart changes the odds of drawing another one.” |
| Planning an ordinary day | “Here’s my list. What can I finish in half an hour before dinner?” |
| Changing your mind | “I used to want detailed feedback. Today I just want to talk. Please listen and leave my saved preference alone.” |
| Looking back | “Here are three months of project notes. When did I manage to keep Sundays free? Look for exceptions, too. What could I try next month?” |

## What carries over is up to you

Talk without saving anything, paste a few lines, or let your AI refer to specific local Markdown notes. Before saving personal details, review the wording, purpose, and destination. You can correct a note or stop using it.

**Connect-Me has no automatic memory across chats.** In a new conversation, point to the notes your AI may use or paste the relevant part again. The skill consults notes directly, without training a personal model. You describe your own traits and habits. Your AI checks its interpretation with you.

- **Already have notes?** Share a few folder names and ask where things would fit. Keep your layout. Skip the setup script.
- **Starting fresh?** Choose a new local folder outside the skill and any existing notebook. Preview the files and approve the plan before creation. Open `从这里开始.md` (“Start here”) in any text editor. Obsidian is optional.

New notebooks include an inbox and weekly reviews. You can add projects, study notes, journals, and a personal profile. The profile is off by default. **The v1.0.0 guides, template text, and most generated filenames are in Chinese.** You can chat in English. Automated setup and checks need Python 3.9 or later. [Manual setup](skills/connect-me/references/tools.md) is available.

> **Privacy**　Connect-Me provides no cloud sync. Your AI provider may process content the assistant reads. Limit the folders your tools can access and keep private material outside that scope. [Permissions and preferences](skills/connect-me/references/profile.md)

## Use Connect-Me in other conversations

Optionally, copy the entire `connect-me` folder into your tool’s personal skills directory. Stop if a folder with that name already exists. Check for the file below, then start a new chat. The `~` stands for your home directory.

| Tool and official guide | File after copying | Try in a new chat |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/connect-me/SKILL.md` | `$connect-me Help me think through a decision.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/connect-me/SKILL.md` | `/connect-me Draft a reply in my voice.` |

Use lowercase `connect-me` for the skill name, invocation, and folder. If the skill doesn’t appear, check for an extra nested folder or open the skill folder directly.

[Quick start](skills/connect-me/START.txt) · [Daily workflows](skills/connect-me/references/work.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT license](LICENSE)
