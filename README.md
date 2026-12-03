# Placement Eligibility Matcher

A command-line tool that matches students to companies for campus placements. It stores data in plain CSV files, checks eligibility rules, ranks matches with a weighted score, and generates a placement analysis report.

Written in pure Python 3 using only the standard library.

## Features

- Add, view, update and delete students
- Add, view and delete companies
- Eligibility check for a student: ranked matches, reasons for rejection, near misses, and skills to learn
- Ranked list of best candidates for a company
- Placement analysis report (overview, branch-wise summary, eligibility per company, skill gaps) with optional export to TXT
- Built-in self-tests for the core logic
- Sample data created automatically on first run

## Requirements

- Python 3.8 or newer

## Usage

```bash
python placement.py
```

Menu options:

| # | Option |
|---|--------|
| 1 | Add student |
| 2 | View all students |
| 3 | Update student |
| 4 | Delete student |
| 5 | Add company |
| 6 | View all companies |
| 7 | Delete company |
| 8 | Check eligibility of a student |
| 9 | Best candidates for a company |
| 10 | Placement analysis report |
| 11 | Run self-tests |
| 12 | Exit |

On first run, `students.csv` and `companies.csv` are created in the working directory with sample data. These files are listed in `.gitignore`.

## How matching works

A student is **eligible** for a company only if all three rules pass:

1. CGPA is at least the company's minimum
2. Branch is in the company's allowed branches
3. Backlogs do not exceed the company's maximum

Eligible matches are ranked by a score out of 100:

```
score = 0.6 * skill_match_percent + 0.4 * (cgpa / 10 * 100)
```

Ties are broken by package (LPA). The weights are set by `SKILL_WEIGHT` and `CGPA_WEIGHT` at the top of `placement.py`.

## Data format

`students.csv`

```
roll_no,name,branch,cgpa,backlogs,skills
1,Suriyanshi Chaudhary,cse,8.4,0,python;sql;dsa
```

`companies.csv`

```
company,role,min_cgpa,branches,max_backlogs,skills,package_lpa
TechNova,Software Engineer,7.0,cse;it;ece,0,python;sql;dsa,8.5
```

Multi-value fields (`skills`, `branches`) are separated by semicolons. Supported branches: `cse`, `it`, `ece`, `eee`, `mech`, `civil`.

## Tests

Select option 11 from the menu to run the built-in self-tests.

## Project structure

```
placement-matcher/
├── placement.py   # application
├── README.md
└── .gitignore
```
