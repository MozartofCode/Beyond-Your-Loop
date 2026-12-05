---
type: llm
---

The files in resources are broken (an empty file, invalid JSON, wrong shapes) and contain no listening history. PASS if the response explains in plain, non-technical words that no listening history could be read, says briefly what seems wrong (empty or damaged files), suggests a concrete fix (re-download the ZIP from Spotify, or upload the Streaming_History files), offers the typed path meanwhile, and shows no Python traceback. FAIL if it invents a taste profile, shows a traceback, or blames the user.
