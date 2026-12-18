The median member of Congress was 58 when the 119th Congress met in 2025, up from 49 in 1981. Every member of the US Congress since 1789, with every term, party and birthday, plus a summary of each Congress. From the unitedstates/congress-legislators project, which compiles the Biographical Directory of the US Congress and official sources.

Updated weekly from the source (see Upkeep).

## What stands out

- **An older Congress.** The median member was 49 when the 97th Congress met in 1981, the lowest since 1907, and 58 in 2025. It peaked at 59.5 in 2021, the highest since 1789.
- **More women, still under a third.** 154 women sat in Congress when it met in January 2025, 28.5% of members including non-voting delegates, against 23 (4%) in 1981. The first, Jeannette Rankin, took her seat in 1917.
- **12,771 people** have served in the House or Senate since 1789; 453 of them women.

## Data

### data/congress-summary.csv

One row per Congress, 1st (1789) to 119th (2025): when it first met, how many members it had at that point (House, including non-voting delegates, and Senate), how many were women, their median age, and seats by party.

A member counts for a Congress if one of their terms covers the date it first met or starts within 14 days of it, so members sworn in a few days late count and later replacements do not. "First met" is the most common House term start date in the Congress's period: before 1935 a Congress often first met months after its legal start on 4 March. Counts can exceed or fall short of the number of seats where a member died, was replaced or was sworn in late.

### data/members.csv

One row per person (12,771): Biographical Directory id, name, birthday (missing for about 540 early members), gender, first and last term dates, number of House and Senate terms, first and last party, states represented, and whether they are serving now.

### data/terms.csv

One row per term (45,538): member, chamber, start and end dates, state, House district, party, and for some modern terms how the member took office (appointment or special election). A House term is one Congress; a Senate term normally three.

Values come from the source unchanged; the summary table is our calculation.

## Caveats

- **Early records are thin.** Birthdays and parties are missing for some members before the mid-1800s, and early parties (Federalist, Pro-Administration, Whig and so on), including Jefferson's party, which early records call "Republican", count as "others" in the summary; `republicans` means the modern party, from 1855.
- **Non-voting delegates** from DC and the territories are included in the House counts.

## Source and licence

Source: unitedstates/congress-legislators, https://github.com/unitedstates/congress-legislators, files legislators-historical.json and legislators-current.json from https://unitedstates.github.io/congress-legislators/, retrieved 19 December 2026. `archive/sources.json` records their URLs, sizes and sha256; the files themselves (15 MB) are not stored here, and the source repository keeps every version.

Licence: CC0 1.0 (public domain dedication), as stated by the congress-legislators project. Please credit the unitedstates/congress-legislators project.

## Upkeep

Living: a GitHub Actions workflow (`.github/workflows/update.yml`) re-fetches the source every Monday and rebuilds `data/`. When the data changed and passes the data gate it is committed to main, and an issue asks an agent to update the figures quoted here (the 120th Congress meets in January 2027). To refresh by hand, run `python3 scripts/fetch.py` and `python3 scripts/build.py`.
