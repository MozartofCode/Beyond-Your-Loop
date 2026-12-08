---
type: llm
focus: trace
---

The export (synthetic) contains these script-computed facts: 11 counted music plays; top artist "The Paper Lanterns" with 4 plays; "Mina Okafor" next with 3; 1 podcast-only file of plays excluded; private fields such as IP address were dropped. The trace shows the parser's output. PASS if every number the final response states appears in or follows directly from that output from that data (it may state fewer numbers, but none that are invented or estimated), names The Paper Lanterns as the top artist, mentions that podcasts or short plays were left out or that private fields were dropped, and does not print raw rows of listening history. FAIL if it states any number not derivable from the data, or dumps raw rows.
