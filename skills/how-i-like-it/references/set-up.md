# Set up or remove

Run `node scripts/sync.mjs`. When it says `ready`, tell the person only this, in their language: `Done. From your next conversation I answer short and to the point. Shall I fit it to you now?` If they say yes, follow "First time" in [SKILL.md](../SKILL.md). If the script could not write in a file of theirs, tell them which line to add.

To remove the rules from every agent, run `node scripts/sync.mjs remove`. `me.md` stays.
