# Contributing

Thanks for helping keep this list true. Free tiers change all the time, and a
correction is worth as much as a new entry.

## Adding or fixing an entry

Every entry is one bullet in `README.md`, in this exact shape:

```markdown
- [Name](https://example.com) — one line on what it is. **Free:** the real limits, in numbers. **Card:** No. **Catch:** the one honest downside.
```

Rules:

1. **No card, no trial.** If signup needs a card, or the free plan converts to
   paid on a timer, it does not belong here. (`**Card:** Yes` exists only so
   the checker can flag entries that slipped in.)
2. **Numbers, not adjectives.** "Generous" tells nobody anything. Write the
   caps, and what happens at the cap: pause, drop, or bill.
3. **The catch is not optional.** Pause-after-idle, branding, a daily cap
   hiding behind a monthly one — whatever would surprise a new user.
4. **Check the provider's own pricing page**, not a blog post about it, and
   bump the section's "Last checked" date in the same PR.
5. One service per PR, alphabetical order is not required — put it where a
   reader comparing options would look.

## Before you open the PR

```bash
python3 check_links.py           # format check, must pass
python3 check_links.py --online  # optional: also verifies every link answers
python3 -m pytest tests/ -q      # if you touched the checker
```

CI runs the offline check on every PR, and the online check weekly.
