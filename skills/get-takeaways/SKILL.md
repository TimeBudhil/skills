---
name: get-takeaways
description: "List what this conversation produced as three plain lists in chat: potential features, decisions and action items, one line per item. Reads no docs and writes no files, so it works anywhere. Use when the user runs /get-takeaways, or asks for the takeaways, action items or a recap of what was decided in this conversation, for example after a prototype or a long discussion."
---

# Get takeaways

List what this conversation produced, so possible features and decisions aren't lost.

**Read no file and write no file,** run no command and start no agent: the conversation is the only source, so this works in an empty folder. There is no JUMPPOINT offer and no other follow-up.

## Process

1. **Collect.** Go through this conversation from the start and pick out each potential feature, decision and action item. List only what was said in this conversation: nothing you think of now, and nothing from docs, code or memory. An idea or action that Claude raised earlier in the conversation and the user hasn't taken up is listed too, marked `(AI-generated suggestion)`; once the user adopts it, it's listed without the mark. An idea or item the user rejected isn't listed as open; the choice to reject it may be listed as a decision. Done when every message has been covered.
2. **Sort.** Put each item in one list:
   - **Potential features:** ideas for something to build that nobody has committed to or rejected.
   - **Decisions:** choices the user made or agreed to. An AI-generated suggestion the user didn't answer isn't a decision.
   - **Action items:** things someone said they would do or asked to have done, and that are still to do.
   Done when each item is in exactly one list.
3. **Reply** with the three lists and nothing after them, as plain bullets, one line per item, with no tables, IDs or commentary. Always show all three headings; an empty list says `none`. Done when the reply holds the three lists.

```text
**Potential features**
- <item>
- <item Claude raised, not yet taken up> (AI-generated suggestion)

**Decisions**
- <item>

**Action items**
- none
```
