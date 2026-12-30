# Set up or remove

1. Run `node scripts/sync.mjs status` and tell the person which agents would get the rules.
2. When they agree, run the script with no command.
3. Say which agents have it and where `me.md` is. New sessions follow it.
4. If `me.md` still has a `## First time` section, do what "First time" in `SKILL.md` says.

To remove the skill's rules from every agent, run `node scripts/sync.mjs remove`. `me.md` is kept.
