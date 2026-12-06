# HeteroskedasticGP Method Card

## Definition from source
- Source anchor: `botorch/botorch/models/`
- Version-guard placeholder for heteroskedastic noise modeling route.

## When to use
- Use only after confirming concrete heteroskedastic API in installed BoTorch version.
- Use when noise variance clearly depends on input region.

## When not to use
- Avoid direct import by name without version verification.
- Avoid when evidence for heteroskedastic noise is weak.

## Minimal call pattern (runnable)
```python
from botorch import models

# Version guard: class export depends on installed BoTorch version.
print(hasattr(models, 'HeteroskedasticGP'))
```

## Evidence anchors
- `botorch/botorch/models/`
