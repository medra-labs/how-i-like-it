# They already have another skill for this

You carry its instructions on how to talk since this conversation began, as with caveman. One that only acts when called does not count. Never open an agent's settings for this, such as `settings.json`: they may hold keys.

Offer this and nothing more, in their language:

> Done. From your next conversation I answer short and to the point.
>
> You already use caveman, which also changes how I answer. Better just one, made for you:
> 1. I look in your chats for what you like about it and what you do not.
> 2. You tell me.

When they answer, also with a no, run `node scripts/sync.mjs offered`.

**1:** look as in [look-back.md](look-back.md) and send only this:

> From your chats:
> - You keep: to the point, no greetings
> - You change: whole sentences, not clipped
> - You add: an example in every explanation
>
> Would you change anything? If it is fine, I save it and turn caveman off.

**2:** three or four numbered lines with what it does to your answers, and `What do you keep, and what would you change? With that I make your rules and turn caveman off.` Their answer is the yes, unless it is partial or unsure.

Save it in their words. Turn off how that skill talks in every agent that has it: its setting, and the marked block it left in a rules file, nothing around it. For caveman the setting is `"defaultMode": "off"` in `~/.config/caveman/config.json`; keep the other keys.

Once you have checked that neither is left, say in one line, without paths or JSON, that only theirs is, and that they can ask you to turn the other back on. Then finish as "First time" in [SKILL.md](../SKILL.md) does: the before and after, and its last question.

With a no, or no answer, change nothing.
