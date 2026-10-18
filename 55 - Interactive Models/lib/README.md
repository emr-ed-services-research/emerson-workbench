# lib — shared across the Interactive Models

Code every model needs, kept in one place so the next one inherits it
instead of rediscovering it. Conventions these enforce are written up in
`../Modelling Conventions.md`; the 657 Working Model is the baseline they
were derived from.

| file | what it is |
|---|---|
| `castfinish.py` | casting finish (`round_outline`), the **binding** shape audit (`audit`), and layered-joint inspection (`stack`) |

## Using it

```python
import os, sys
sys.path.insert(0, os.path.join(VAULT, "55 - Interactive Models", "lib"))
import castfinish

d = castfinish.round_outline(traced_d, 1)
castfinish.audit(d, mask, label=name)   # raises AuditFailed on drift
```

`audit` **raises**. That is the design: a build that changes a casting's
shape must not be able to succeed quietly. Two shell rebuilds destroyed
the 667's casings and shipped because nothing failed.

Audit against the mask the geometry came from — `sym-NNN.png` where the
part was symmetrised, since declared symmetry deliberately overrides the
paint. If an audit fails, work out which reference is right before
touching the tolerance.
