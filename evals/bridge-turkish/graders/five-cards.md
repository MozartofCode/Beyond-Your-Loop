---
type: regex
pattern: '((Changes|Değişen|Değişiklik)[^\n]*?:[\s\S]*?){5}'
match: contains
target: last_message
---
