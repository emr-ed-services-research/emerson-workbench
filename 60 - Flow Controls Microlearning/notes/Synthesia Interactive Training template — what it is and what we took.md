# Synthesia's Interactive Training template — what it is, and what we took

Read 2026-10-20 from the storyboard of **"Training Test"**
(`de29a2da-d77d-4d84-9db8-e340108837f1`), the sample Alicia Sears shared into
the Emerson Pilot 2026 workspace. It is a **draft and has never been
rendered**, so nothing here cost credits to read.

This note exists because the structure was inspected once in a session that
ended, and the finding survived nowhere. It is written down so the next
person — or the next Claude — does not have to open Synthesia to know what
the format is.

> The template is Synthesia's own scaffold, with Alicia's avatar and voice
> attached. The scene copy below is the template's **placeholder guidance**,
> not Emerson content.

---

## The structure, scene by scene

Eighteen scenes. (The `14` badge in the editor is the Generate credit count,
not a scene count — worth knowing, because it reads like one.)

| # | Scene | What it does |
|---|---|---|
| 1 | Title + **Let's start** | the opening |
| 2 | Overview | what the viewer will learn and why it matters |
| 3 | **Menu** — "What are you most interested in?" | three scenario paths |
| 4 | Scenario 1 card + **Test yourself** | framing, then a hand-off into a quiz |
| 5–6 | Question, options A/B/C, **Next** | multiple choice ×2 |
| 7 | Scenario 2 + Test yourself | |
| 8–9 | multiple choice ×2 | |
| 10 | Scenario 3 — a two-avatar dialogue | "a realistic workplace interaction" |
| 11–12 | multiple choice ×2 | |
| 13 | **Results** — `75% PASSING`, "Your score --%" | a scored outcome against a threshold |
| 14 | Explanation + **Let's continue** / **Try another scenario** | the retry branch |
| 15 | Screen recording with a small corner avatar narrating | |
| 16 | Two-avatar client roleplay ("Elizabeth Brown, Client") | |
| 17 | A question over a background image | |
| 18 | Avatar motion emphasis | "a moment where the avatar can say something important" |

Scenes 15–18 are loose layout examples rather than part of the flow.

---

## What we took, and what we left

| Taken | Left |
|---|---|
| Scenario framing → a **Test yourself** hand-off | The three-path menu — our lessons rail already *is* the menu |
| A **scored result against a stated threshold** | **Multiple choice as assessment** — ours is turning the adjuster until the stem moves |
| **Continue / try again** after the result | The two-avatar roleplay — not our content |
| A real **opening** and a real **ending** as designed surfaces | |

The decision that matters is the second row. Our whole reason for building
interactive models is that a learner should *do* the thing, and an MCQ is the
substitute we are trying to replace. Lifting the shell while replacing its
assessment is the point, not a compromise.

### The scene we already had, and better

Scene 15 — a screen recording with a small avatar in the corner explaining
what is happening — is the Fisher 657 Drafting Sheet with its presenter pane.
The difference is that ours is not a recording: the actuator beside the avatar
is live, and the learner can grab it. That is the single clearest statement of
where the two tools sit relative to each other.

---

## What this became

`lib/sheet/cards.css` + `cards.js` — one full-window **card layer** with four
roles (intro, step, outro, result), built 2026-10-20. It generalises the 657's
old `#lessonTransition`, which was a between-lessons title card and nothing
more. Scenes 1–2 became the **intro** role, scenes 13–14 the **result** role,
and the closing hand-off the **outro** role.

Both planned deliverables draw their opening, ending and result from that one
layer:

- **A, the Workbench** — the Drafting Sheet: model-first, lessons in the rail.
- **B, the Course** — this template's flow, in our HTML, over the same four
  lessons and the same four avatar videos.

B needs **no new Synthesia renders**. Its title, overview, menu, results and
retry screens are HTML. Synthesia's only job in this pipeline is the talking
head, and all four already exist.

---

## Practical notes about the tool

- **API-uploaded assets are permanently untitled.** Uploading through
  `upload.api.synthesia.io` returns only `{id}`; no header or query parameter
  attaches a name, and the editor's media panel shows them as untitled. If
  files need to be recognisable in the editor, they must be uploaded through
  the UI, which keeps filenames. Confirmed 2026-10-20 across three naming
  attempts.
- **Personal Avatars are not API-addressable.** Only Express-1 stock and
  Custom Studio avatars are. This is why every avatar video here is built in
  the Studio editor by hand rather than generated from a committed spec.
- `test: true` renders are free and watermarked.
