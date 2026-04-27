# Ablation Study Results

**Best Configuration**: no_flow_richer_scorer_only
**Worst Configuration**: discrete_bucket_not_flow
**Efficiency Range**: 0.000000

## Rankings by Learning Gain Efficiency

| Rank | Configuration | Efficiency | Delay | Δ Efficiency | Δ Delay |
|------|---------------|------------|-------|--------------|---------|
| 1 | no_flow_richer_scorer_only | 0.016461 | 3 | +0.000000 | +0 |
| 2 | no_richer_scorer_passatk_only | 0.016461 | 3 | +0.000000 | +0 |
| 3 | no_novelty_term | 0.016461 | 3 | +0.000000 | +0 |
| 4 | no_semantic_features | 0.016461 | 3 | +0.000000 | +0 |
| 5 | nearest_pairing_not_ot | 0.016461 | 3 | +0.000000 | +0 |
| 6 | discrete_bucket_not_flow | 0.016461 | 3 | +0.000000 | +0 |

## Configuration Details

### no_flow_richer_scorer_only

**Description**: 去掉 flow，只保留 richer scorer

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000

### no_richer_scorer_passatk_only

**Description**: 去掉 richer scorer，只用原始 pass@K

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000

### no_novelty_term

**Description**: 去掉 novelty term

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000

### no_semantic_features

**Description**: 去掉 repairability / semantic fragility 特征

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000

### nearest_pairing_not_ot

**Description**: 用 nearest-neighbor pairing 代替 OT pairing

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000

### discrete_bucket_not_flow

**Description**: 用 discrete bucket scheduler 代替 continuous flow

- Learning Gain Efficiency: 0.016461
- Saturation Delay: 3 rounds
- Coverage Entropy: -0.000
- Frontier Alignment: 1.000
