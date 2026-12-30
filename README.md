# Hierarchical Risk Parity (HRP) Portfolio Lab (`hierarchical-risk-parity-hrp-lab`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** implementation of Marcos López de Prado's **Hierarchical Risk Parity (HRP)** algorithm: correlation-distance matrix, single-linkage agglomerative clustering, quasi-diagonalization, and recursive bisection — avoiding unstable covariance matrix inversion.  
> 零依赖纯 Python 实现经典 **层次风险平价（HRP）** 资产配置算法：相关系数距离矩阵、层次聚类、准对角化重排与递归二分逆方差分配，彻底规避传统均值方差矩阵求逆不稳定问题。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/hierarchical-risk-parity-hrp-lab.git
cd hierarchical-risk-parity-hrp-lab
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m hrp_lab --lm-studio --report docs/sample_hrp_report.html
open docs/sample_hrp_report.html
```

---

## How HRP Works — 4-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Correlation-Distance Matrix (`correlation_distance`) (构建相关系数距离矩阵)**  
   Convert pairwise correlations $\rho_{ij}$ into a true Euclidean metric $d_{ij} = \sqrt{\frac{1}{2}(1 - \rho_{ij})}$ so highly correlated ETFs (like `SPY`, `QQQ`, `IWM`) sit close together.
2. **Step 2 — Single-Linkage Clustering & Quasi-Diagonalization (层次聚类与准对角化重排)**  
   Group correlated assets into a dendrogram and reorder the covariance matrix so similar assets are adjacent along the diagonal.
3. **Step 3 — Recursive Bisection Allocation (`compute_hrp_allocation`) (递归二分逆方差分配)**  
   Split the ordered list in half repeatedly, allocating weight inversely proportional to each sub-cluster's variance—zero matrix inversion required.
4. **Step 4 — Local LM Studio Investment Committee Brief (`--lm-studio`) (本地 LM Studio 投委会简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for an executive portfolio allocation memo, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
