# lib/vendor

Third-party libraries, vendored so a page stays a single self-contained
file. Nothing here is edited.

| File | What | Why it is here |
|---|---|---|
| `three.r128.min.js` | three.js r128, MIT, from cdnjs | the 3D part proofs revolve geometry with it |

**Why vendored rather than linked.** Every page in this folder opens
over `file://` with no fetches, and the first 3D page was written
against a CDN link as a deliberate exception. The exception lasted
about five minutes: a headless render on 2026-12-08 came back with
"three.js did not load" and an empty stage, on a machine that had
loaded it successfully a few minutes earlier. A proof that renders
nothing when the network blinks is not a proof.

589 KB is real weight, and it is the price of the page working every
time it is opened. Re-fetch with:

    curl -L -o lib/vendor/three.r128.min.js \
      https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js
