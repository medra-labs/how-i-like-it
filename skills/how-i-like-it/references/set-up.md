# Set up or remove

Run `node scripts/sync.mjs`, and tell the person which agents have the rules and where `me.md` is. They follow them from the next conversation. If the script could not write in a file of theirs, tell them which line to add. If `me.md` has a `## First time` section, do that too.

To remove the rules from every agent, run `node scripts/sync.mjs remove`. `me.md` stays.
