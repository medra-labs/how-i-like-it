# Set up or remove

Run `node scripts/sync.mjs` until it says `ready`.

If another skill, such as caveman, already changes all your answers, stop here and follow [other-skill.md](other-skill.md): it has its own offer. If not, this is what the person needs to hear, in their language, even if they already had rules. Files and steps can wait until they ask.

> Done. From your next conversation I answer short and to the point.
>
> Shall I fit it to you?
> 1. I go over your past chats and tell you what you repeat.
> 2. I show you some answers and you choose.

When they answer, follow "First time" in [SKILL.md](../SKILL.md). If they say no, just run `node scripts/sync.mjs offered`. If the script could not write in a file of theirs, tell them which line to add.

To remove the rules from every agent, run `node scripts/sync.mjs remove`. `me.md` stays.
