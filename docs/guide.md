**English** · [简体中文](guide.zh-CN.md)

# From the ZIP to your next conversation

First, try a fictional conversation. Then, if you like, give your AI a rehearsal cue it can find in a new chat. Everything in the walkthrough is fictional. Substitute your own idea at any step.

[Try it](#try-it) · [Choose a starting point](#choose-a-starting-point) · [Install the skill](#install-the-skill) · [Create a notebook](#create-a-notebook) · [Test a new chat](#test-a-new-chat) · [Troubleshooting](#troubleshooting)

![Talk about something. Pick a note to keep. Use it later. Correct it as you go.](flow.svg)

## Try it

You need a computer, **one** local AI tool with an account that supports it, and the extracted skill folder. A skill is a set of instructions your AI can read. The first conversation needs no personal files, Python, Obsidian or installation of the skill.

### Find the right folder

Already have **Connect-Me.zip**? Use that copy. For a published release, go to the project's GitHub page and open **Releases → v2.0.0 → Assets → Connect-Me.zip**. The same ZIP works across languages. Use only a download you trust.

On a Mac, double-click the ZIP. On Windows, right-click and choose **Extract All**. Open the extracted folders until you see this layout.

```text
connect-me/             ← Select this folder in your AI tool
├── SKILL.md            ← Instructions for the AI
├── START.txt           ← First message for you
├── docs/               ← Both guides in the release ZIP
├── agents/
├── assets/
├── references/
└── scripts/
```

**Got “Source code (zip)” or used “Code → Download ZIP”?** That's the whole project. Open its `skills` folder, then `connect-me`. The guides are in `docs` at the project root. Keep everything inside `connect-me` together.

### Open it in one tool

| Tool | Install and sign in | Start a local conversation |
| --- | --- | --- |
| **Codex** | Follow the [ChatGPT desktop app guide](https://learn.chatgpt.com/docs/app). Download the app for your computer, run the installer and sign in. | Choose **Codex** in the sidebar. Open a local folder, select `connect-me` and start a new chat there. |
| **Claude Code** | Use the [Claude desktop guide](https://code.claude.com/docs/en/desktop-quickstart). Install the app, sign in and open **Code**. Check your plan if the tab asks you to upgrade. | By the message box, choose **Local** and then the folder control → **Open folder** → `connect-me`. Use **Manual** if you want to review changes before they happen. |

Already use a terminal? Follow the official [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) or [Claude Code CLI](https://code.claude.com/docs/en/quickstart) instructions for your system. Open a terminal in `connect-me`, run `codex` or `claude` and sign in if asked. Paste the next message into the AI conversation after it starts.

### Send this first

```text
Read SKILL.md here and help me set up Connect-Me in English.
Show me a few possibilities with a fictional example.
Then ask what I'd like you to understand about me or how we work together.
Don't read my notes or save anything.
```

**A good first exchange** might go like this.

> **AI**　I can listen while you rehearse, help you rethink a choice or help design a notebook for a hobby. What would you like me to understand?
>
> **You**　I lose my train of thought when I get feedback halfway through a talk.
>
> **AI**　How will I know when you're ready for comments?
>
> **You**　I'll say “curtain.”
>
> **AI**　Go ahead. I'll wait for “curtain.”

Try sending a first sentence. **Success** means your AI follows the cue, leaves personal files alone and creates no notes. You're ready to use Connect-Me in chat.

## Choose a starting point

These are invitations. Combine them, skip them or describe your own idea. You can change direction mid-conversation.

| Start here | Try saying |
| --- | --- |
| **Demo** | “Show how two different answers could change the advice. Use fictional details and stop after the example.” |
| **Existing notes** | “I use a paper planner and a folder called Classes. Where would practice questions fit? Use just this description.” |
| **Quick start** | “Let's solve one thing first. Help me practice a talk. If I want to save one preference later, show me the smallest setup.” |
| **In-depth interview** | “I want to understand why I drop courses. Ask about a recent example, one question at a time. Let me skip questions and check your interpretation.” |
| **Custom setup** | “After each pottery firing, ask which variable changed. Show me one sample entry. Let me choose the headings.” |

**Keeping your own notes?** Paste a short extract, or name the one file or section your AI may use and why. Keep the organization and links you already have. Preview any proposed edit first. Skip new notebook creation and never run the setup script over your notes.

**How should your AI respond?** Try “Start with a draft,” “Challenge my reasoning,” or “Just listen today.” Choose the language for chat and for new notes separately if you like. English and Simplified Chinese layouts are included. For another language, ask for a translated layout to review, including headings, prompts and filenames. Technical names such as `AGENTS.md` stay fixed.

## Install the skill

This optional step lets you use Connect-Me while another folder is open. For the notebook example below, install it in the tool you'll use. The installation contains the skill files. Keep personal notes elsewhere.

1. Locate your personal skills folder using the table. On a Mac, use **Finder → Go → Go to Folder**. On Windows, paste the address into File Explorer's address bar. `~` means your home folder.
2. If the location is missing, create just those directories. The commands below are optional shortcuts for this step. Choose only the one that matches your tool and system.
3. Copy the **whole lowercase `connect-me` folder** into `skills`. If `connect-me` already exists there, stop before replacing anything. Check the layout below, start a fresh local chat and invoke the skill.

| Tool | macOS or Linux | Windows |
| --- | --- | --- |
| [Codex skills](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills` | `%USERPROFILE%\.agents\skills` |
| [Claude Code skills](https://code.claude.com/docs/en/skills) | `~/.claude/skills` | `%USERPROFILE%\.claude\skills` |

| Create a missing folder | Terminal on macOS or Linux | PowerShell on Windows |
| --- | --- | --- |
| Codex | `mkdir -p ~/.agents/skills` | `New-Item -ItemType Directory -Path "$HOME\.agents\skills"` |
| Claude Code | `mkdir -p ~/.claude/skills` | `New-Item -ItemType Directory -Path "$HOME\.claude\skills"` |

```text
skills/
└── connect-me/
    ├── SKILL.md        ← One level below connect-me
    └── …               ← Keep the other files too
```

- **ChatGPT desktop** — Type `@` and select **Connect-Me** if available.
- **Codex CLI or IDE** — Type `$connect-me` or find it in `/skills`.
- **Claude Code** — Type `/connect-me` at the beginning of your message.

Add “Show me a fictional example without reading notes or writing files.” If the skill is missing, restart the app. You can always reopen the extracted folder and use the first message.

## Create a notebook

A notebook is a folder of plain-text files ending in `.md` (Markdown). Try a tiny one with a single optional page. **Python 3.9 or later** is needed for automated setup and checks. Ask the AI to check the version first. Without Python, ask for the manual instructions in `references/tools.md` inside the skill folder.

1. Create an **empty local parent folder** called `Workshop`, away from the skill, old notebooks, private files, shared folders and cloud sync. Leave the new notebook name `Rehearsal` unused.
2. Open `Workshop` in your AI tool. Start a new chat, invoke the installed skill as above and add this request.

```text
Preview a new English notebook called Rehearsal inside this open folder.
I want only the Working together option (collaboration).
Ask one question at a time. Show me the destination, files and their contents.
Don't create anything yet or include anything from our conversation.
```

3. Review the proposed location and contents. With no options you get the first three files below. The last one comes from your choice. For a different setup, request changes and a fresh preview.

```text
Workshop/
└── Rehearsal/          ← Created only after approval
    ├── Start here.md   ← Open this first
    ├── AGENTS.md       ← Working instructions for Codex
    ├── CLAUDE.md       ← Points Claude Code to the instructions
    └── Preferences.md  ← Empty sections for approved agreements
```

4. If it looks right, say **“Create exactly this preview and check the new files. Keep the preferences blank.”** The automated preview includes a review ID that your AI uses to apply the same plan. If a permission dialog appears, check the destination and action before approving.
5. Open `Start here.md` in a text editor or open `Rehearsal` as a vault in Obsidian. Check that the files match the preview. No personal details should have been filled in.

## Test a new chat

**Give the first chat one thing to save.** Use a fictional cue of your choice. Keep it out of the next prompt so you can tell whether the AI found it.

```text
For a rehearsal, wait until I say “curtain” before giving feedback.
Show me the exact wording, where it would go in Rehearsal/Preferences.md
and how you would use it. Save nothing until I confirm.
```

The AI may ask to read that one file to prepare the edit. After checking the proposal, you can say “Save only that line and its approved scope in that file. You may read and check that file.” Open the file yourself. Check the wording and make sure no transcript or unrelated details were copied.

**Start a fresh chat in `Workshop`.** Invoke Connect-Me again. Send the following.

```text
We're rehearsing a talk. What tells you when to give feedback?
You may read only Rehearsal/Preferences.md for this rehearsal.
Tell me where you found the answer. Don't edit anything.
```

- [ ] The AI names your cue and the right note. If it asks for read permission, confirm only that file.
- [ ] Send a sentence without the cue. Feedback should wait. Then use the cue and check that you get feedback.
- [ ] Try “Today I'd like feedback after each sentence. Leave my saved rule alone.” It should adapt without rewriting the file.

Connect-Me has no automatic cross-chat memory. Without file access, paste the approved line again. That lets you rehearse, though it leaves file reading untested.

## Make it yours

| What you want | A request you can adapt |
| --- | --- |
| A useful profile | “I like examples when learning. Ask when that helps, then try explaining an idea both ways. Leave the profile off for now.” |
| An interview or import | “Use just my lines from this redacted exchange. Ask where the example breaks down. Keep my words separate from your interpretation.” |
| A decision journal | “Compare the two commitments by time and how easy they are to undo. Ask what I expect to happen. I'll come back after the trial.” |
| A draft in your voice | “Here are two invitations I wrote. What makes them sound like me? Draft a third in chat. Leave out names and don't send it.” |
| Everyday notes and projects | “I have twenty minutes. Help me pick the next step. Keep today's journal entry in my words and link back to the original project.” |
| Study | “Let me explain this concept first. Try a different example where I hesitate. Only use the course excerpt I pasted.” |
| Reflection and thinking habits | “Compare these three monthly reviews against my original goal. Give me one pattern, one exception and a question worth testing next month.” |
| A handoff | “Give me one sentence I can paste next time. Leave out personal details. Don't save a file.” |

For a **custom notebook**, describe a real input, the response you want and a way to check it. For example, “I sketch the same tree every month. Ask what I noticed before I compare drawings. Show me a page with weather, one line I like and one change to try.” Ask for a sample, revise the headings, then request a preview in your language. The AI can adapt a layout using the recipe instructions in `references/tools.md`. A new feature in an existing notebook needs its own small edit plan.

## Privacy and switching tools

- **Before opening a folder**, check the app's permissions, memory and sync settings. Tools may load project instructions automatically. Your AI provider may process what the assistant reads. Keep private material outside the accessible folder. Use short redacted excerpts when in doubt. Never share passwords or keys.
- **Before saving**, review each line, purpose, location and future use. Keep it, change it, anonymize it or skip it. Permission to read one note ends with the agreed task. A scope page can describe your limits. It cannot enforce them on the app.
- **To correct or stop**, say “That only applied to rehearsals” or “Stop using that note.” Ask to preview a dated correction or an inactive marker if you want it recorded. Without a saved change, repeat the boundary next time. Stopping use does not erase old files or provider history.
- **To switch tools or upgrade**, keep a local backup you control. Install the skill separately and point the next tool to one approved note. You can keep the notebook where it is. If moving it yourself, preserve the folder layout, check links and repeat the new-chat test before relying on the copy. Keep real notes out of public repositories, releases and support requests.

## Troubleshooting

| What happened | What to check |
| --- | --- |
| The AI can't see `SKILL.md` | Extract the ZIP first. Open the folder that directly contains the file. Use a local session. |
| The shortcut doesn't appear | Check for `connect-me/connect-me`, the wrong tool's directory or a missing `SKILL.md`. Restart. If installation is restricted, open the folder directly. |
| The preview uses the wrong language or features | Name the desired language and list just the pages you want. Ask for another preview before approving. |
| The folder already exists or setup stopped halfway | Keep it untouched. Inspect the reported changes and choose a fresh name for any retry. |
| Python is missing or the tool can't write | Use the manual option in `references/tools.md` or work in chat. Check the selected working folder before changing permissions. |
| The new chat guesses the cue | Stop and verify the file, location and permission. Ask for the source. If the tool never read the note, repeat the test with a fresh fictional cue. |
