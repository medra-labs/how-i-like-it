# Set up or remove

Run `node scripts/sync.mjs`, and tell the person which agents have the rules and where `me.md` is. They follow them from the next conversation. If the script made a copy of a file of theirs, or could not write in one, tell them where the copy is or which line to add. If `me.md` has a `## First time` section, do that too.

To remove the rules from every agent, run `node scripts/sync.mjs remove`. `me.md` stays. If a copy of a file of theirs stays too, say where.
