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
PYTHONPATH=src python3 -m hrp_lab --report docs/sample_hrp_report.html
open docs/sample_hrp_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
