# Translation review (subagent pass over all 8,972 unique lines)

139 findings: 5 high (clipped system strings), 65 medium, 69 low.
By type: consistency 97 · accuracy 14 · name 14 · localization 9 · typo 5.

- Accuracy: very high. About 14 real meaning errors, mostly gender or referent slips (Lady Arpa, Homeros "he", the Andersen name, an idiom for "fishy").
- Voice and jokes are localized well. Official Marl Kingdom names are correct.
- Main problem: terminology drift between menus, the quest board and the story. Heart Shard vs Fragment of Feeling; quest and reward item names vs the item list; Linzabel.

All findings are applied in tl/tm_zreview.json, together with:
- the follow-up rename of "Fragment of X" items to "X Shard";
- one more clipped string ("About Data Install").

The glossary is updated to the decisions above. Per-line details: findings_00–14.jsonl.
