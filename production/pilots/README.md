# Documentary pilots (draft, not approved, not for publication)

Assignment: [PR #1 comment 7249658779](https://github.com/jchardukian/YouTube-5k-Challenge/pull/1#issuecomment-7249658779):
prepare 3–5 documentary pilots with free production work only. No publishing, no spend.
Format basis: [Research 3.0 §8](../../research/v3/validation-2026-11-29.md), F1 "How X Actually Worked" plus F3 "Anatomy of".
D-0004 (format decision) is still open. These pilots are its test material, not a commitment.

| # | Pilot | Template | Script | Thumbnail mock | Status |
|---|---|---|---|---|---|
| P1 | How Alcatraz Actually Worked, Day to Day | F1 | [script](P1-alcatraz/script.md) | [png](P1-alcatraz/thumbnail-mock.png) | draft (~1,530–1,640 words); all citations snippet-only; needs fact-check |
| P2 | How 3,000 Sailors Actually Lived Inside a WWII Aircraft Carrier (was "5,000": sources give ~2,600–3,448 for USS Intrepid) | F1 | [script](P2-wwii-carrier/script.md) | [png](P2-wwii-carrier/thumbnail-mock.png) | draft (~1,530–1,640 words); all citations snippet-only; needs fact-check |
| P3 | Anatomy of the Antwerp Diamond Heist | F3 | [script](P3-antwerp-heist/script.md) | [png](P3-antwerp-heist/thumbnail-mock.png) | draft (~1,536 words, 6 [UNVERIFIED]); snippet-only; needs fact-check + legal read |
| P4 | How the Titanic's Kitchens Fed 2,200 People | F1 | not started | — | next run |
| P5 | Anatomy of the Bangladesh Bank Heist | F3 | not started | — | next run |

## Quality gate before any pilot is called "ready" (proposed)
1. Every factual sentence has a citation the reviewer can open. No `[UNVERIFIED]` lines remain. Snippet-only citations are replaced by the page itself.
2. A human-sounding voice is used (blocked: voice decision). The robotic `flite` voice is for timing only.
3. The first 30 seconds state a concrete question and promise its answer. No channel intro.
4. Every visual has a licence row in `assets.csv` ([asset rules](../asset-inventory.md)).
5. The title and thumbnail have been checked against YouTube search for duplicates (blocked: network).
6. ChatGPT reviews the script and the packaging; Claude records the decision.

## Pipeline status
- Working: code-drawn visuals, captions, assembly, timing with the placeholder voice (`production/samples/make_samples.py`), thumbnail mocks (`make_thumbs.py`).
- Blocked: archival images (network), publishable voice (decision + possibly budget), search checks (network).
