# Privacy-First Local LM Studio FNOL Claims Classifier (`lm-studio-fnol-claims-classifier`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency** InsurTech First-Notice-of-Loss (**FNOL**) triage classifier mapping messy adjuster shorthand notes into closed-set P&C reserving lines (`AUTO_BI`, `AUTO_PD`, `PROP_WATER`, `PROP_FIRE`, `COMM_LIAB`) with initial case-reserve recommendations and local **LM Studio (`http://localhost:1234/v1`)** strict JSON classification + offline fallback.  
> 零依赖、隐私优先的财险报案（FNOL）智能分拣器：将非结构化理赔速记自动归入五大准备金三角险种并估算初始个案准备金，原生接入本地 **LM Studio** 严格 JSON 分类。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/lm-studio-fnol-claims-classifier.git
cd lm-studio-fnol-claims-classifier
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m fnol_classifier --report docs/sample_fnol_report.html
open docs/sample_fnol_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
