![Connect-Me](docs/cover.svg)

**English** · [简体中文](README.zh-CN.md)　·　[Download ZIP & try it](#try-it)　·　[Setup guide](docs/guide.md)　·　[Examples](#examples)

# AI knows almost everything. Except you.

Your AI can explain how to negotiate a job offer in a dozen languages. Tell it *“They called again,”* and you may have to explain the last two years of your life.

**Connect-Me** is an open-source skill for Codex and Claude Code. It helps you build a personal knowledge base your AI can use. You decide which parts of a conversation, a project or a decision are worth keeping in ordinary Markdown files. Next time, let your AI consult the notes that matter.

One person saves their favorite turns of phrase. Another saves the bets they got wrong and asks their AI to challenge the next one. You can invent a use of your own.

**What would you love to stop explaining?**

## “They called again.”

> **You**　The studio offered me the lead job again. Should I take it?

With that question alone, your AI might suggest comparing salary, hours and opportunities for growth. Now give it two lines from your notebook.

> **Two years ago**　I turned it down. I went into illustration because I wanted to draw.
>
> **Last Friday**　Stayed late helping the new artists with their first book cover. Best part of my week.

The same question takes a different turn.

> **AI**　You wanted to keep drawing. Lately you’ve enjoyed teaching. Are you ready to spend more time leading the team?
>
> **You**　I’ve always loved teaching. It was the meetings I couldn’t stand.
>
> **AI**　I misread that. Let’s find out where the hours actually go. How about asking the studio this?
>
> “Could you walk me through the lead’s calendar from last week? I’m curious how much time they spent drawing, working with artists and sitting in meetings.”

Keep the correction, change the wording or leave the conversation here. This story and the examples below are fictional.

## How it works

![Talk about something. Choose what to save in your notes. Let your AI use it in a new conversation. Correct it as you go.](docs/flow.svg)

Start with a real question, ask your AI to interview you or bring a few lines you’ve already written. Review what it proposes to keep, where it goes and how it might help. When you come back, point to the relevant notes or paste an excerpt. **New chats don’t automatically inherit your history.**

## Examples

**What you collect changes what you can ask.**

| Keep a little of… | Then try… |
| --- | --- |
| Your own messages, like “tomorrow maybe? coffee’s on me” | “I can’t do tonight. Offer to buy noodles on Thursday.” → “can’t tonight. thursday maybe? noodles are on me” |
| The reasons behind your decisions | “Which of my predictions keep missing the mark? Find one case that goes against your theory.” |
| Your project notes and preference for rough drafts | “Pick up the prototype.” → “We stopped at the empty screen. Here’s a first pass at the copy. *No recipes yet. Add the one you could make in your sleep.*” |
| The explanations that finally made sense | “Remember how baking helped me understand ratios? Can we try that with percentages?” |
| An ordinary week | “I said I wanted more time outdoors. Looking at my journal, what actually got me out the door?” |

A birdwatcher might invent a whole new use for Connect-Me. *“Help me make a field notebook. Every time I guess a bird by its call, ask what I heard before we check the answer.”*

Describe your own idea. Ask for a layout, a template and a way to use it together. You can change all three.

## Try it

1. Already have **Connect-Me.zip**? Unzip it. To get a published build on GitHub, choose **Releases → v2.0.0 → Assets → Connect-Me.zip**. Using a source download? Find [skills/connect-me](skills/connect-me).
2. In Codex or Claude Code, open the **connect-me** folder containing [SKILL.md](skills/connect-me/SKILL.md).
3. Write in your preferred language. To try a conversation without sharing personal files, paste this.

```text
Read SKILL.md and use Connect-Me in English.
Show me how one fictional note could change your advice.
Ask what I’d like my AI to understand about me.
Don’t read my personal notes or save anything.
```

You can stay in chat, start a new notebook or use a few existing notes where they are. Obsidian is optional.

**[Walk me through setup →](docs/guide.md)**　From opening the ZIP to picking up a conversation in a new chat.

## Today’s AI won’t be your last.

You can read, edit and move your notes yourself. If you switch assistants, give the next one access to just the parts you choose. You can also tell it when an old observation no longer fits.

Connect-Me doesn’t train a personal model or sync your files. Your AI provider may process what the assistant reads. Set file permissions in your AI tool and keep private material outside its reach. [Privacy and security](SECURITY.md)

Found a use we didn’t imagine? [Contribute a fictional example](CONTRIBUTING.md) and keep your real notes private.

**We built the starting point. You decide what it becomes.**

[First conversation](skills/connect-me/START.txt) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
