# ECO346 Lab Exam, Part II: FA24-BED-015

Focus country: Belgium (BEL). Focus district: Kurram. Changes: W1 and D3.
Run from the repository root: `python code/w1.py` and `python code/d3.py`.

## W1: 2018 against 2023 (Equal Earth, same palette and limits, 0-40%)

- Map units with a 2018 value (ISO_A3_EH): **171** (2023: 169)
- Belgium: **5.280%** in 2018 (2023: 9.534%)

![W1](figures/w1_solar_2018_vs_2023.svg)

I was right: coverage is about the same and Belgium was lower in 2018. I missed that Lesotho and Ukraine have 2018 values but none for 2023, so coverage is not identical. The shared colour scale makes the growth visible: the 2018 map is much paler, with a maximum of 16.3% against 40%. With separate scales, similar colours would have meant different shares, hiding the change.

## D3: no survey weights (Fisher-Jenks, five classes)

- Kurram, unweighted: **3.08%** (weighted: 3.23%), class **1** (unchanged)
- Unweighted breaks: 1.37 (minimum), 8.93, 15.43, 24.00, 30.77, 53.33

![D3](figures/d3_weighted_vs_unweighted.svg)

I was right: Kurram barely moved because its two food-insecure households (of 65) have weights close to the others. Elsewhere weights matter more: 24 districts change class, partly because the breaks also move, and Mohmand's share changes by 8.5 points. A map shows the statistic we calculate; survey weights are needed for it to represent the district's households, not just the sample.
