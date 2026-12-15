# Childcare availability and maternal employment across four Russian regions, 2019–2022

Research project for the course *Python for Population and Development* (HSE University, Master's programme "Population and Development", 2026).
Author: Khadizha Inalova.

## Question

How are childcare availability and the employment of mothers related in four contrasting Russian regions (Saint Petersburg, Tatarstan, Buryatia and Dagestan) in 2019–2022, and did changes in childcare provision within regions go together with changes in mothers' employment?

The paper is in `paper.pdf`.

## Data

All data are official regional statistics from EMISS (https://www.fedstat.ru), downloaded as SDMX files on 15 December 2026:

| EMISS id | Indicator | Agency | Years used |
| --- | --- | --- | --- |
| 59824 | Employment rate of women with preschool-age children (0–6), % | Rosstat, Labour Force Survey | 2019–2022 |
| 59825 | Employment rate of women with children under three, % | Rosstat, Labour Force Survey | 2019–2022 |
| 59529 | Gross preschool enrolment ratio, % of children aged 1–6 | Rosstat | 2019–2022 |
| 59530 | Preschool places per 1,000 children | Rosstat | 2019–2022 |
| 59578 | Availability of preschool education for children aged 1.5–3, % | Ministry of Education | 2019–2022 |
| 60905, 60906 | Availability for ages 2 months–3 and 3–7 (used only to describe the definition) | Ministry of Education | — |

The analysis covers 2019–2022 because EMISS publishes the regional employment indicators only for these years. The comparison set is 82 non-overlapping regions: the 85 regions present in every file, minus the Nenets, Khanty-Mansi and Yamalo-Nenets autonomous okrugs, whose figures are also included in Arkhangelsk and Tyumen oblasts. Definitions, file checksums and known issues of the data are in `data/README.md`.

## Method

- Descriptive comparison of the four regions in 2019 and 2022 and their ranks among 82 regions.
- Share of each indicator's variance that lies between regions.
- Spearman rank correlations across 82 regions: by year, for 2019–2022 averages and for 2019–2022 changes.
- OLS regressions of mothers' employment on childcare: pooled with year effects, and with region and year fixed effects (standard errors clustered by region); the same models for the four regions alone (HC1 standard errors).

The results describe associations, not causal effects.

## Main results

- Across regions, preschool enrolment and the employment of mothers of children aged 0–6 are strongly associated (Spearman ρ = 0.65 for 2019–2022 averages; pooled slope 0.42 points of employment per point of enrolment).
- Within regions, changes are barely related (ρ = 0.12 for 2019–2022 changes; fixed-effects slope 0.23, 95% CI −0.05 to 0.50).
- For children under three, availability of places rose by 16–26 points in the four regions, while the employment of their mothers fell by 13.9 points in Buryatia and 10.2 points in Tatarstan.

## Repository structure

```
childcare-maternal-employment-russia/
├── README.md
├── paper.pdf                      the article
├── requirements.txt               Python packages
├── notebooks/
│   └── analysis.ipynb             all calculations, tables and figures
├── scripts/
│   └── download_emiss.py          downloads the EMISS files again
├── data/
│   ├── README.md                  sources, definitions, selection, checksums
│   ├── raw/                       EMISS SDMX files + download log
│   └── processed/
│       └── panel.csv              region-year panel made by the notebook
└── outputs/
    ├── figures/                   Figures 1–3 (PNG)
    └── tables/                    Tables 2–3 and variance shares (CSV)
```

## How to reproduce the results

1. Install Python 3.10 or newer. With Anaconda, all packages are usually already there. Otherwise run:

   ```
   pip install -r requirements.txt
   ```

2. Open the notebook:

   ```
   jupyter notebook notebooks/analysis.ipynb
   ```

3. Choose *Kernel → Restart & Run All*. The notebook needs no internet connection. It reads `data/raw/` and writes `data/processed/panel.csv`, `outputs/tables/` and `outputs/figures/`.

Where each result of the paper comes from:

| Paper | Notebook section | File |
| --- | --- | --- |
| Table 1 (indicators) | text only | — |
| Table 2 | 4 | `outputs/tables/table2_regions_2019_2022.csv` |
| Table 3, Spearman rows | 6 | `outputs/tables/table3a_spearman.csv` |
| Table 3, regression rows | 7 | `outputs/tables/table3b_regressions.csv` |
| Variance shares (section 5.3) | 5 | `outputs/tables/variance_shares.csv` |
| Figure 1 | 8 | `outputs/figures/fig1_enrolment_employment_trends.png` |
| Figure 2 | 8 | `outputs/figures/fig2_toddler_availability_employment_trends.png` |
| Figure 3 | 9 | `outputs/figures/fig3_levels_and_changes.png` |
| Regions at 100% availability (sections 3 and 6) | 3 | printed output |

Tested with Python 3.10, pandas 2.3.3, numpy 2.2.6, scipy 1.15.3, statsmodels 0.15.0 and matplotlib 3.10.9.

### Downloading the data again

```
python scripts/download_emiss.py          # downloads files that are missing
python scripts/download_emiss.py --force  # downloads every file again
```

The script uses only the Python standard library. If fedstat.ru does not answer, run it again later: it retries several times and keeps the files that are already downloaded. EMISS values can be revised, so a new download can differ from the files in `data/raw/`. The notebook always uses the files in `data/raw/`.

## Use of AI assistance

I used Claude (Anthropic), a large language model, for two separate parts of the project.

### Code

Claude worked as a coding assistant at each step of the analysis, all in Python:

1. **Finding the data.** Claude looked up the EMISS (fedstat.ru) indicators for maternal employment and preschool provision and found that regional employment data are published only for 2019–2022.
2. **Downloading.** Claude wrote `scripts/download_emiss.py`, which requests each indicator from EMISS as an SDMX file using the Python standard library (`urllib`), retries when the server does not answer and records a checksum for every file. While checking the first download, it found that the export mixed urban, rural and total values, and changed the script to request totals only.
3. **Building the panel.** In `notebooks/analysis.ipynb`, Claude wrote the code that reads the SDMX files (`xml.etree`), joins the indicators into a region-year table with pandas, removes the three autonomous okrugs that overlap their parent regions and checks the result (number of regions, missing values, ranges). It also compared the enrolment series with the *Regions of Russia* data compiled by Tochno.st.
4. **Statistics.** Descriptive tables and regional ranks (pandas), Spearman rank correlations (SciPy), pooled and fixed-effects OLS regressions with clustered and HC1 standard errors (statsmodels), and the share of variance between regions.
5. **Figures.** Figures 1–3 are drawn with matplotlib. Claude checked each figure for overlapping labels and readable text and fixed the layout.
6. **Reproducibility.** Claude ran the notebook from an empty kernel (*Restart & Run All*) and checked that it writes the same files. I then ran it on my own computer with newer package versions (pandas 3.0, statsmodels 0.14) and got the same numbers.

### Paper

Claude searched for the literature and checked every DOI in the references against its record, drafted the text in English, built the tables and compared every number in the paper with the notebook output.

I chose the research question, the four regions and the period, approved the analysis plan and reviewed the results and the text. The interpretation and the final text are my responsibility.

## Data licence

EMISS materials are published under the Creative Commons Attribution 3.0 licence (fedstat.ru). Source: EMISS, Federal State Statistics Service and Ministry of Education of the Russian Federation.
