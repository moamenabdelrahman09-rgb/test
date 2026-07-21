# Phase 5 Validation Report — 8-Week Meal Program

**Date:** 2026-07-15
**Library:** Recipe Library v1.1 (`book/recipe-index.md` · **365** recipes after WRP-021 removal)
**Scope:** 56 days · `week-01` … `week-08` / `days/day-01` … `day-07`
**Source of truth = live day files** (`week-*/days/day-*.md` Day totals tables)

---

## Verdict: **PASS**

| Metric | Result |
|--------|--------|
| Days checked | 56/56 |
| Errors remaining | **0** |
| Macro window (kcal · P) | All 56 in **1950–2050** · **175–185** |
| Fat/Fiber window | All 56 in **55–70** g F · **25–35** g Fiber |
| Index ID existence | All Day totals IDs present in recipe-index |
| Variety log | `VARIETY_LOG.md` rewritten 56 rows from live |
| Weeks 05–08 | Synced to current `recipe-index.md` kcal/P + card-sum C/F/Fiber |

---

## Fat / Fiber method

Per-day Fat and Fiber in day header tables are **card sums**:

1. Resolve each Day totals slot ID → recipe file via `recipe-index.md`.
2. Parse F and Fiber from the card (`### لكل حصة` / `لكل حصة:` / Total / Per serving).
3. Round to integers and write into the day header macro table.
4. Engine windows Fat **55–70** · Fiber **25–35**.

### Days outside Fat/Fiber window (card-sum)

| G | W-D | Fat | Fiber | Status |
|--:|-----|----:|------:|--------|
| — | — | — | — | **None** — all 56 days in Fat **55–70** · Fiber **25–35** |

---

## Summary table — all 56 days (from LIVE day files)

| G | W-D | kcal | P | Fat | Fiber | Window K/P | BRK | LUN | DIN | Eve treat | Index |
|--:|-----|-----:|--:|----:|------:|:----------:|-----|-----|-----|-----------|:-----:|
| 01 | W01-D01 | 1974 | 184 | 60 | 33 | OK | BRK-001 | LUN-001 | DIN-017 | — | OK |
| 02 | W01-D02 | 2006 | 178 | 67 | 27 | OK | BRK-004 | LUN-016 | DIN-039 | DST-005 | OK |
| 03 | W01-D03 | 1973 | 184 | 57 | 32 | OK | BRK-016 | LUN-013 | DIN-040 | DST-017 | OK |
| 04 | W01-D04 | 1961 | 183 | 57 | 32 | OK | BRK-003 | LUN-037 | DIN-012 | DST-028 | OK |
| 05 | W01-D05 | 1957 | 182 | 56 | 30 | OK | BRK-009 | LUN-003 | DIN-023 | DST-026 | OK |
| 06 | W01-D06 | 1988 | 178 | 70 | 27 | OK | BRK-010 | LUN-031 | DIN-008 | DST-014 | OK |
| 07 | W01-D07 | 1969 | 181 | 70 | 34 | OK | BRK-013 | LUN-004 | DIN-027 | — | OK |
| 08 | W02-D01 | 1971 | 182 | 67 | 35 | OK | BRK-011 | LUN-028 | DIN-002 | DST-036 | OK |
| 09 | W02-D02 | 1968 | 180 | 60 | 30 | OK | BRK-012 | LUN-014 | DIN-007 | DST-005 | OK |
| 10 | W02-D03 | 1983 | 181 | 57 | 31 | OK | BRK-008 | LUN-040 | DIN-029 | DST-005 | OK |
| 11 | W02-D04 | 2000 | 177 | 65 | 34 | OK | BRK-017 | LUN-019 | DIN-028 | ICE-008 | OK |
| 12 | W02-D05 | 2017 | 180 | 65 | 35 | OK | BRK-019 | LUN-035 | DIN-003 | — | OK |
| 13 | W02-D06 | 2003 | 183 | 57 | 34 | OK | BRK-005 | LUN-007 | DIN-018 | DST-017 | OK |
| 14 | W02-D07 | 1980 | 185 | 67 | 30 | OK | BRK-024 | LUN-006 | DIN-014 | — | OK |
| 15 | W03-D01 | 2047 | 182 | 62 | 34 | OK | BRK-007 | LUN-008 | DIN-039 | DST-026 | OK |
| 16 | W03-D02 | 1985 | 180 | 68 | 32 | OK | BRK-027 | LUN-002 | DIN-022 | DST-024 | OK |
| 17 | W03-D03 | 1955 | 184 | 55 | 32 | OK | BRK-018 | LUN-011 | DIN-032 | DST-040 | OK |
| 18 | W03-D04 | 1976 | 177 | 70 | 26 | OK | BRK-015 | LUN-005 | DIN-026 | ICE-005 | OK |
| 19 | W03-D05 | 1988 | 184 | 70 | 28 | OK | BRK-020 | LUN-010 | DIN-008 | DST-017 | OK |
| 20 | W03-D06 | 1995 | 183 | 65 | 33 | OK | BRK-006 | LUN-030 | DIN-019 | DST-030 | OK |
| 21 | W03-D07 | 2012 | 183 | 58 | 32 | OK | BRK-028 | LUN-024 | DIN-031 | DST-025 | OK |
| 22 | W04-D01 | 1990 | 182 | 68 | 29 | OK | BRK-008 | LUN-027 | DIN-007 | DST-004 | OK |
| 23 | W04-D02 | 1959 | 182 | 59 | 28 | OK | BRK-025 | LUN-038 | DIN-029 | DST-036 | OK |
| 24 | W04-D03 | 1970 | 185 | 58 | 28 | OK | BRK-030 | LUN-033 | DIN-025 | DST-040 | OK |
| 25 | W04-D04 | 1968 | 184 | 62 | 30 | OK | BRK-023 | LUN-021 | DIN-039 | DST-025 | OK |
| 26 | W04-D05 | 2003 | 179 | 67 | 26 | OK | BRK-029 | LUN-036 | DIN-033 | DST-016 | OK |
| 27 | W04-D06 | 1995 | 181 | 65 | 27 | OK | BRK-022 | LUN-011 | DIN-003 | DST-005 | OK |
| 28 | W04-D07 | 2013 | 184 | 60 | 29 | OK | BRK-026 | LUN-040 | DIN-022 | DST-025 | OK |
| 29 | W05-D01 | 1962 | 178 | 70 | 30 | OK | BRK-006 | LUN-005 | DIN-011 | — | OK |
| 30 | W05-D02 | 1956 | 184 | 66 | 33 | OK | BRK-007 | LUN-012 | DIN-019 | DST-021 | OK |
| 31 | W05-D03 | 2005 | 185 | 61 | 33 | OK | BRK-009 | LUN-013 | DIN-031 | — | OK |
| 32 | W05-D04 | 1951 | 180 | 67 | 28 | OK | BRK-010 | LUN-034 | DIN-014 | DST-003 | OK |
| 33 | W05-D05 | 1955 | 178 | 60 | 33 | OK | BRK-011 | LUN-027 | DIN-016 | — | OK |
| 34 | W05-D06 | 1979 | 185 | 60 | 31 | OK | BRK-012 | LUN-020 | DIN-017 | DST-015 | OK |
| 35 | W05-D07 | 1985 | 183 | 63 | 35 | OK | BRK-013 | LUN-019 | DIN-018 | — | OK |
| 36 | W06-D01 | 1967 | 184 | 68 | 34 | OK | BRK-014 | LUN-036 | DIN-010 | — | OK |
| 37 | W06-D02 | 1975 | 178 | 70 | 33 | OK | BRK-015 | LUN-033 | DIN-020 | DST-003 | OK |
| 38 | W06-D03 | 1954 | 185 | 58 | 32 | OK | BRK-017 | LUN-039 | DIN-021 | — | OK |
| 39 | W06-D04 | 1977 | 183 | 68 | 35 | OK | BRK-018 | LUN-030 | DIN-022 | ICE-001 | OK |
| 40 | W06-D05 | 1964 | 184 | 70 | 31 | OK | BRK-016 | LUN-002 | DIN-023 | — | OK |
| 41 | W06-D06 | 1964 | 185 | 61 | 30 | OK | BRK-020 | LUN-028 | DIN-031 | DST-014 | OK |
| 42 | W06-D07 | 1992 | 178 | 67 | 32 | OK | BRK-022 | LUN-015 | DIN-025 | — | OK |
| 43 | W07-D01 | 1966 | 182 | 65 | 32 | OK | BRK-023 | LUN-010 | DIN-007 | — | OK |
| 44 | W07-D02 | 1952 | 181 | 58 | 28 | OK | BRK-024 | LUN-034 | DIN-027 | DST-017 | OK |
| 45 | W07-D03 | 1957 | 182 | 61 | 35 | OK | BRK-017 | LUN-011 | DIN-001 | — | OK |
| 46 | W07-D04 | 1963 | 184 | 58 | 32 | OK | BRK-027 | LUN-020 | DIN-029 | DST-009 | OK |
| 47 | W07-D05 | 1983 | 185 | 65 | 30 | OK | BRK-028 | LUN-026 | DIN-030 | — | OK |
| 48 | W07-D06 | 1950 | 182 | 61 | 30 | OK | BRK-029 | LUN-031 | DIN-021 | DST-012 | OK |
| 49 | W07-D07 | 1955 | 185 | 63 | 32 | OK | BRK-030 | LUN-036 | DIN-022 | — | OK |
| 50 | W08-D01 | 1960 | 184 | 61 | 26 | OK | BRK-008 | LUN-016 | DIN-033 | — | OK |
| 51 | W08-D02 | 1953 | 181 | 64 | 29 | OK | BRK-016 | LUN-006 | DIN-034 | DST-034 | OK |
| 52 | W08-D03 | 1957 | 183 | 60 | 27 | OK | BRK-021 | LUN-035 | DIN-035 | — | OK |
| 53 | W08-D04 | 1957 | 181 | 65 | 29 | OK | BRK-025 | LUN-019 | DIN-036 | DST-010 | OK |
| 54 | W08-D05 | 1972 | 175 | 64 | 33 | OK | BRK-006 | LUN-013 | DIN-037 | — | OK |
| 55 | W08-D06 | 1969 | 182 | 70 | 34 | OK | BRK-010 | LUN-005 | DIN-038 | DST-021 | OK |
| 56 | W08-D07 | 1958 | 184 | 62 | 35 | OK | BRK-011 | LUN-024 | DIN-039 | — | OK |

---

### DST / ICE placements (from live)

| Global day | Week-Day | ID |
|-----------:|----------|-----|
| 02 | W01-D02 | DST-005 |
| 03 | W01-D03 | DST-017 |
| 04 | W01-D04 | DST-028 |
| 05 | W01-D05 | DST-026 |
| 06 | W01-D06 | DST-014 |
| 08 | W02-D01 | DST-036 |
| 09 | W02-D02 | DST-005 |
| 10 | W02-D03 | DST-005 |
| 11 | W02-D04 | ICE-008 |
| 13 | W02-D06 | DST-017 |
| 15 | W03-D01 | DST-026 |
| 16 | W03-D02 | DST-024 |
| 17 | W03-D03 | DST-040 |
| 18 | W03-D04 | ICE-005 |
| 19 | W03-D05 | DST-017 |
| 20 | W03-D06 | DST-030 |
| 21 | W03-D07 | DST-025 |
| 22 | W04-D01 | DST-004 |
| 23 | W04-D02 | DST-036 |
| 24 | W04-D03 | DST-040 |
| 25 | W04-D04 | DST-025 |
| 26 | W04-D05 | DST-016 |
| 27 | W04-D06 | DST-005 |
| 28 | W04-D07 | DST-025 |
| 30 | W05-D02 | DST-021 |
| 32 | W05-D04 | DST-003 |
| 34 | W05-D06 | DST-015 |
| 37 | W06-D02 | DST-003 |
| 39 | W06-D04 | ICE-001 |
| 41 | W06-D06 | DST-014 |
| 44 | W07-D02 | DST-017 |
| 46 | W07-D04 | DST-009 |
| 48 | W07-D06 | DST-012 |
| 51 | W08-D02 | DST-034 |
| 53 | W08-D04 | DST-010 |
| 55 | W08-D06 | DST-021 |

---

### Notes
- Source of truth = **live day files**.
- Library count: **365** recipes.
- Weeks 05–08: kcal/Protein from current `recipe-index.md`; Carb/Fat/Fiber from recipe-card sums.
- Weeks 05–08 variety: BRK 7d · LUN/DIN 10d · no consecutive DST/ICE (eve treat slots).

**Verdict PASS** — all 56 live days in kcal/P and Fat/Fiber windows.
