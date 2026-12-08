---
name: huh
description: "Stop: the last message didn't land. Re-pitch it in plain words, with the context it skipped and the project's GLOSSARY terms. Use when the user runs /huh, says they're lost or don't follow, or asks to say that again more simply."
---

# Huh

_Adapted from Matt Pocock's `wait-what` skill (MIT; see README § NOTICE and LICENSE). Kept: the re-pitch of the last message, a little context, simple words, the glossary's terms. Replaced: ASD-STE100 wording becomes plain words; `GLOSSARY-MAP.md` becomes the pack's one `docs/GLOSSARY.md`. Added: numbered steps, and a pointer to the free-text rule for questions._

The user didn't follow your last message. Say it again so it lands. This skill writes no file.

**A question, not a message:** when `/huh`, `/wait-what` or `?` is the free-text answer to a skill's question, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers instead: re-pitch that question and ask it again. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.

## Process

1. **Find what didn't land.** Take your last message to the user (not this skill's own output). Pick out its point: what you did, found, or need from the user. Done when you can state the point in one sentence.
2. **Get the words.** If `docs/GLOSSARY.md` exists, read it whole and use its terms for every domain idea in the message, spelled the way it spells them; never a synonym. Don't open other docs. Done when each domain word you'll use is a GLOSSARY term, or there's no GLOSSARY.
3. **Re-pitch.** Write it again, short:
   - **Context first:** one or two sentences on where we are and why this came up (the task, the step, the file), the part the last message took for granted.
   - **Then the point,** in plain words: short sentences, one idea each, active voice, no jargon a GLOSSARY term doesn't cover. Name IDs (R, D, task numbers) with what they mean, not alone.
   - **Then what you need,** if anything: the one decision or action, and what each choice leads to.
   Don't add new content, change the decision or recommendation, or repeat the old message word for word. Done when the re-pitch is sent and covers context, point and any ask.

The user may run `/huh` again: re-pitch again, simpler and with more context each time.
