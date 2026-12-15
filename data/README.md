# Data

## Source

All files in `raw/` are SDMX-ML exports from EMISS, the Unified Interdepartmental Information and Statistical System (https://www.fedstat.ru), downloaded on 15 December 2026 with `scripts/download_emiss.py`. For every file, `raw/emiss_download_log.csv` records the indicator page, the full indicator title, the years and number of territories in the file, its size, its SHA-256 checksum and the time of download (UTC).

| File | EMISS id | Indicator (EMISS title) | Agency | Years in file | Territories |
| --- | --- | --- | --- | --- | --- |
| `emiss_59824.xml` | 59824 | Уровень занятости женщин, имеющих детей дошкольного возраста | Rosstat | 2019–2022 | 96 |
| `emiss_59825.xml` | 59825 | Уровень занятости женщин, имеющих детей в возрасте до трех лет | Rosstat | 2019–2022 | 96 |
| `emiss_59529.xml` | 59529 | Валовой коэффициент охвата дошкольным образованием, в процентах от численности детей в возрасте 1-6 лет | Rosstat | 2019–2024 | 97 |
| `emiss_59530.xml` | 59530 | Обеспеченность детей дошкольного возраста местами в организациях, осуществляющих образовательную деятельность по образовательным программам дошкольного образования, присмотр и уход за детьми, приходится мест на 1000 детей | Rosstat | 2018–2024 | 97 |
| `emiss_59578.xml` | 59578 | Доступность дошкольного образования для детей в возрасте 1,5 до 3 лет | Ministry of Education | 2019–2026 | 86 |
| `emiss_60905.xml` | 60905 | Доступность дошкольного образования … в возрасте от 2 месяцев до 3 лет (full title in the log) | Ministry of Education | 2019–2025 | 86 |
| `emiss_60906.xml` | 60906 | Доступность дошкольного образования … в возрасте от 3 до 7 лет (full title in the log) | Ministry of Education | 2019–2025 | 86 |

"Territories" counts Russia, federal districts and regions as EMISS lists them.

## Definitions

- **59824, 59825.** Employed women with children of preschool age (59824) or under three (59825) as a percentage of all women with such children, from Rosstat's Labour Force Survey. Both files cite the method approved by Rosstat Order No. 639 of 31 October 2019.
- **59529.** Children on the rolls of preschool organisations at the end of the year divided by the number of children aged 1–6 on 1 January of the next year, times 100. It is a gross ratio and can exceed 100.
- **59530.** Places in preschool organisations per 1,000 children of preschool age.
- **59578.** Federal project indicator of the Ministry of Education. The file cites the method approved by the ministry's order No. 726 of 25 December 2019. The ministry reports it monthly; EMISS shows one value per year. Values are capped at 100%.
- **60905, 60906.** Children of the age group who attend preschool organisations divided by the sum of those children and children of the same age who need a place and do not have one. They are used only to describe the definition of availability.

## Selection used in the analysis

- Years: 2019–2022, the years for which the employment indicators are published.
- Territories: the 85 regions present in every file, minus three autonomous okrugs whose figures are also included in their parent regions: Nenets AO (OKATO 11100000000, inside Arkhangelsk oblast), Khanty-Mansi AO (71100000000) and Yamalo-Nenets AO (71140000000, both inside Tyumen oblast). This leaves 82 non-overlapping regions. Russia as a whole (code 643) is kept as a reference line.
- Study regions (OKATO): Saint Petersburg 40000000000, Republic of Tatarstan 92000000000, Republic of Buryatia 81000000000, Republic of Dagestan 82000000000.

## Known issues

- The EMISS SDMX export of indicators 59529 and 59530 does not label the settlement type. When urban, rural and total values are all selected, they are mixed in one series. The download script therefore selects only the totals («Всего»).
- EMISS enrolment values for 2019–2021 differ from the *Regions of Russia* yearbook figures compiled by Tochno.st, whose notes say these years were not recalculated with the results of the 2020 census. For 2022 the two sources agree. The analysis uses the EMISS series throughout.
- A comment in the files of indicators 59529, 59530, 59824 and 59825 says that figures for Russia as a whole are published without the Donetsk and Luhansk People's Republics and the Zaporozhye and Kherson oblasts.
- In 2022, indicator 59578 equals exactly 100% in 44 of the 82 regions and lies between 99.95% and 99.99% in four more.

## Processed data

`processed/panel.csv` is written by `notebooks/analysis.ipynb`: one row per territory and year (82 regions and Russia, 2019–2022, 332 rows), with the columns

| Column | Content |
| --- | --- |
| `okato` | OKATO code |
| `region_ru` | Region name in Russian |
| `focus_region` | English name for the four study regions, empty otherwise |
| `is_russia_total` | True for Russia as a whole |
| `year` | Year |
| `emp_mothers_0_6` | Indicator 59824, % |
| `emp_mothers_0_2` | Indicator 59825, % |
| `enrol_1_6` | Indicator 59529, % |
| `places_per_1000` | Indicator 59530 |
| `avail_1_5_3` | Indicator 59578, % |
| `avail_0_3` | Indicator 60905, % (no values for 2019) |
| `avail_3_7` | Indicator 60906, % (no values for 2019) |

## Licence

EMISS materials are published under the Creative Commons Attribution 3.0 licence. Source: EMISS (fedstat.ru), Federal State Statistics Service and Ministry of Education of the Russian Federation.
