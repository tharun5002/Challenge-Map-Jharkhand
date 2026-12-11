# Three-presenter run of show

**Deck:** [`docs/ChallengeMap-Redesigned.pptx`](ChallengeMap-Redesigned.pptx) — 12 slides, speaker notes on every slide.
**Slot:** 15 minutes speaking + questions. Each presenter owns four consecutive slides and roughly five minutes.
**Rule:** each person presents their own slides only. Questions are owned by topic (section 5), not by slide, so a question that lands on the wrong person gets redirected in one sentence instead of answered twice.

## 1. The split at a glance

| # | Slides | Section | Presenter | Minutes | Owns this claim |
|---|---|---|---|---|---|
| 1 | 1–4 | The problem, the workflow, the product | **A** — Problem & product | 0:00–5:00 | "Scattered reports become one reviewable brief, and two human decisions stay human." |
| 2 | 5–8 | How the scores work, who uses it, what we tested on | **B** — Scoring & evidence | 5:00–10:00 | "Every ranking and match is a weighted sum you can inspect, computed on a corpus whose answers we know." |
| 3 | 9–12 | Measured results, engineering, next steps | **C** — Results & engineering | 10:00–15:00 | "The numbers are real measurements on synthetic data, they are modest, and we say so." |

Why this cut: A carries the story (why the project exists), B carries the mechanism (how the product decides), C carries the evidence (whether it works). Each block ends on a slide the next block can pick up: A ends on the brief, B ends on the test corpus that produces the results C presents, C ends on the pilot question that closes the talk.

## 2. Presenter A — Problem & product (slides 1–4, 5 min)

| Slide | Time | What to say | Do not |
|---|---|---|---|
| 1 — Cover | 0:40 | Open with the two-neighbour story: same water problem, different words, different districts. Nobody can see the pattern, and nobody knows which partner could act. One sentence on what ChallengeMap is. | Do not read the subtitle aloud. |
| 2 — Two reports | 1:30 | Read both reports. Ask the room whether they describe one problem. Point out that an exact-word search for "handpump" misses the Hinglish report entirely. | Do not claim these are real complaints. Say "from the prototype's fictional brief" out loud, not just on the slide. |
| 3 — Workflow | 1:40 | Walk the four stages. Land the two human decisions: the resident chooses whether to link a duplicate, the administrator chooses whether to publish. | Do not say "the system merges duplicates" — it never merges on its own. |
| 4 — Challenge brief | 1:10 | Three panes: evidence, priority breakdown, partner suggestions. This is the deliverable a university or NGO actually reads. | Do not read the counts on the screen as field data. |

Handoff to B: *"That brief is only as good as its ranking. B will show how the two scores inside it are computed, and what data we tested them on."*

## 3. Presenter B — Scoring & evidence (slides 5–8, 5 min)

| Slide | Time | What to say | Do not |
|---|---|---|---|
| 5 — Priority score | 1:30 | Read the weights off the table: severity 30, people affected 25, volume 20, district coverage 15, recurrence 10. Point at the 69.9 total and note that severity plus population alone are 47 points. Say plainly that the weights are a documented judgement, not a validated policy. | Do not present 69.9 as a measured challenge score — it is a worked illustration. |
| 6 — Partner match | 1:20 | Skills 40, location 25, severity 20, capacity 15. Emphasise that the match returns its four contributions, never a bare number, so an administrator can disagree with it. Mention that proximity is exact-district because we have no validated centroid table. | Do not imply any named organisation has agreed to anything. |
| 7 — Four roles | 1:00 | Public reads, resident reports, administrator reviews and publishes, partner responds. One line: role checks happen in the API, not the navigation. | Do not demo auth here; it belongs to the engineering slide. |
| 8 — Test corpus | 1:10 | 15,000 generated reports, 2,000 held out on a different seed, 24 districts, 12 domains, 71 sub-issues, 1,500 planted duplicates. The point: we know the right answers, so the next slides can be scored. | Do not skip the synthetic caveat to save time. It is the whole point of this slide. |

Handoff to C: *"Because the generator plants the answers, we can measure the pipeline instead of describing it. C has those measurements, the stack, and what would make this a pilot."*

## 4. Presenter C — Results & engineering (slides 9–12, 5 min)

| Slide | Time | What to say | Do not |
|---|---|---|---|
| 9 — Duplicate detection | 1:30 | Best F1 0.743 at cutoff 0.85: 1,115 of 1,500 planted pairs found, 387 false suggestions, 385 missed. Say why the product only suggests: at 74% precision, an automatic merge would corrupt records. The API runs at 0.86, next to the measured optimum. | Do not quote F1 without the threshold. 0.743 is meaningless alone. |
| 10 — Clustering | 1:30 | Mixed-language sample ARI 0.253, English-only slice 0.442, held-out 0.244. The gap is the point: character TF-IDF separates Devanagari from Latin script before it separates topics, and language ARI 0.175 confirms it. A multilingual embedding is the designed fix and it is not measured. | Do not call any clustering result "good" and do not claim SBERT was evaluated. |
| 11 — Engineering | 1:00 | Three layers, 127 tests, Argon2id plus rotating refresh tokens, SQLite behind one store module. Name the three real gaps: SQLite instead of Postgres, in-process rate limits, synchronous re-cluster job. | Do not say "production-ready" or "scalable". Also do not say 1.000 routing — that is a synthetic ceiling, and B already covered the corpus. |
| 12 — Next steps | 1:00 | Three things a pilot must establish: real complaint text with a two-annotator agreement check, TF-IDF versus SBERT on the same benchmark, and one partner following a brief into the field. Close on the pilot question printed on the slide. | Do not promise dates, partners or deployment. |

## 5. Question ownership

First eight topics cover almost every question the deck invites; the last two are cross-cutting.

| If the question is about… | Answers | Backup detail |
|---|---|---|
| Why Jharkhand, why this problem | A | `docs/MASTER_PLAN.md` §4 |
| Where the data comes from / is synthetic OK | B | `docs/DATA.md` |
| Submission flow, duplicate linking, cross-account merge rule | A | `docs/ARCHITECTURE.md` §4 |
| Priority weights and whether they are validated | B | `models/priority_weights.json` |
| Matching formula and district proximity | B | `models/matching_weights.json` |
| Roles, permissions, authentication | B | `api/README.md` role matrix |
| Duplicate F1, thresholds, cross-district recall | C | `docs/RESULTS.md`, duplicate detection |
| Clustering ARI/NMI, why K-Means is still in the product | C | `docs/RESULTS.md`, clustering table |
| SQLite vs Postgres, rate limits, async jobs | C | `docs/ARCHITECTURE.md` §9 |
| What is not implemented / what you would do next | C leads, A adds the honest-claims line | `docs/VIVA.md` §3–4 |

Redirect line if a question lands on the wrong person: *"That one is C's — C, do you want it?"* Then stop talking.

## 6. Rehearsal checklist

- [ ] Run the deck end to end twice with a timer; each block must land under 5:00 including its handoff.
- [ ] Agree the three handoff sentences verbatim — the seams are where three-person talks lose a minute each.
- [ ] Each presenter reads only their own slides' speaker notes; notes carry the sources for every number.
- [ ] Decide the demo question in advance. The deck stands alone; if you also demo, put submission and duplicate interception in A's block and re-clustering in C's, and cut one slide from each to pay for it.
- [ ] Agree that nobody quotes a number they cannot point to in `docs/RESULTS.md` or `models/*.json`.
- [ ] Rehearse the two hardest questions: "is any of this real?" (B) and "why is your clustering score so low?" (C).

## 7. Claims to avoid, in any block

From `docs/VIVA.md` §4: no "real Jharkhand complaints", "verified", "official data", no CC0 benchmark result, no SBERT evaluation, no Cohen's kappa, no "HDBSCAN is best", no automatic duplicate merging, no "production-ready", no district labelled "worst". The 1.000 routing accuracy is a synthetic ceiling and must be said with that phrase attached.
