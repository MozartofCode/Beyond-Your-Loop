# Optional: a weekly reminder

Offer this **once**, after the first dig, in one line: *"Want a weekly nudge? I can explain how to set one up."* Only
explain if they say yes. The dig works without any of this.

## Option A: a scheduled task in Claude (paid plans)

Claude's desktop app can run **scheduled tasks** (in Cowork) on Pro, Max, Team and Enterprise plans. Features vary
by plan and change over time, so tell the person to look for **Scheduled** in the sidebar. If they don't see it,
use option B.

Steps to tell them:

1. Open the Claude desktop app → **Cowork** → **Scheduled** → **New task**.
2. Frequency: **Weekly**, on the day and time they like to listen (Sunday morning is popular).
3. Paste this prompt, with their Passport pasted where it says, and update it whenever the Passport changes:

   ```
   Use the beyond-your-loop weekly-dig skill. It's time for my weekly album.
   Here is my current Music Passport:

   <paste the whole Passport here>

   Ask me how last week's album went (I'll answer when I open this), then choose this week's album.
   ```

4. Each run is a **fresh session**, which is why the Passport has to be in the prompt. Claude can't open their
   saved files on its own. After each dig, they should copy the updated Passport back into the task.

Be honest that this is a bit fiddly. Many people prefer option B.

## Option B: a calendar or phone reminder (works for everyone)

A weekly repeating reminder titled **"Weekly dig 💿"** with a note:

> Open Claude, attach music-passport.md, and say "my weekly dig".

## Option C: a Claude Project

If they use **Projects**, they can create a "Music" project, add `music-passport.md` to its files, and start each
week's chat there. They still need to replace the file with the updated Passport after each dig.

## Never

- Don't promise notifications you can't confirm.
- Don't use streaks, missed-week counts or guilt in reminders.
