# Experiment: does posting time matter? (started 2026-12-03, owner request)

**Question:** do some publish slots (Central Time) get noticeably more early views than others?

| Video | Format | Slot | Type of slot |
|---|---|---|---|
| V2 long-form | Long | Thu Dec 3, 7:55 pm | Weekday evening |
| V3 X-ray | Short | Sat Dec 5, 6:00 pm | Weekend evening |
| V1 microwave | Short | Mon Dec 7, 12:00 pm | Weekday lunch |
| V4 glue | Short | Wed Dec 9, 7:00 am | Weekday morning |
| P2 Titanic | Long | Tue Dec 8, 7:00 pm | Weekday evening |
| P2 Turn | Short | Thu Dec 10, 7:00 pm | Weekday evening |
| P2 Mariana | Short | Sat Dec 12, 12:00 pm | Weekend lunch |
| P2 Flooding | Short | Mon Dec 14, 7:00 am | Weekday morning |

**What gets measured** (from YouTube Studio; numbers stay out of this public repo):
- Views and the "viewed vs. swiped away" rate at 2 h, 24 h and 72 h after publish.
- Shorts are compared only with Shorts, and long-form only with long-form.

**Honest limits:**
- One video per slot, and topic and novelty dominate. This can only flag a large effect (more than about 2× early views).
- New-channel Shorts are distributed over several days, so the first-hour pull matters less than it does for long-form.

**Decision rule:**
- Keep rotating slots until each slot type has at least 3 Shorts.
- Then post at the best-performing slot. If no slot is clearly ahead, go back to the default (weekday lunch).
