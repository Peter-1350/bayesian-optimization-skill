# qMultiFidelityKnowledgeGradient Method Card

## Definition from source
- Source anchor: `botorch/botorch/acquisition/knowledge_gradient.py`
- `qMultiFidelityKnowledgeGradient` extends KG to settings with fidelity features and cost-aware tradeoffs.
- It is designed for multi-fidelity experiments where cheaper evaluations inform expensive ones.

## When to use
- Use when a fidelity variable is available.
- Use when the experiment cost varies by fidelity.
- Use when lookahead value and cost-aware learning matter.

## When not to use
- Avoid when no fidelity feature exists.
- Avoid when a simpler single-fidelity acquisition is sufficient.

## Minimal call pattern
```python
import torch
from botorch.acquisition.knowledge_gradient import qMultiFidelityKnowledgeGradient
from botorch.sampling.normal import SobolQMCNormalSampler

acqf = qMultiFidelityKnowledgeGradient(
    model=model,
    num_fantasies=16,
    sampler=SobolQMCNormalSampler(sample_shape=torch.Size([64])),
    current_value=current_value,
)
value = acqf(test_X)
```

## Evidence anchors
- `botorch/botorch/acquisition/knowledge_gradient.py`
- `botorch/test/acquisition/test_knowledge_gradient.py`
