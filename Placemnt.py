"""Placement Eligibility Matcher.

A command-line tool that stores students and companies in CSV files, checks
which companies each student is eligible for, ranks matches by a weighted
skill/CGPA score, and generates a placement analysis report.

Run with:  python placement.py
"""

import csv
import os
from datetime import datetime

STUDENT_FILE = "students.csv"
COMPANY_FILE = "companies.csv"
REPORT_FILE = "placement_report.txt"

STUDENT_FIELDS = ["roll_no", "name", "branch", "cgpa", "backlogs", "skills"]
COMPANY_FIELDS = ["company", "role", "min_cgpa", "branches",
                  "max_backlogs", "skills", "package_lpa"]
BRANCHES = ["cse", "it", "ece", "eee", "mech", "civil"]

SKILL_WEIGHT = 0.6
CGPA_WEIGHT = 0.4

SAMPLE_COMPANIES = [
    ["TechNova", "Software Engineer", 7.0, "cse;it;ece", 0, "python;sql;dsa", 8.5],
    ["DataWorks", "Data Analyst", 6.5, "cse;it;ece;eee", 1, "python;sql;excel", 6.0],
    ["BuildCorp", "Site Engineer", 6.0, "civil;mech", 1, "autocad;excel", 4.5],
    ["CircuitPro", "Hardware Engineer", 7.5, "ece;eee", 0, "embedded;c;circuits", 7.0],
    ["WebCraft", "Web Developer", 6.0, "cse;it", 2, "html;css;javascript", 5.5],
]

SAMPLE_STUDENTS = [
    ["1", "Suriyanshi Chaudhary", "cse", 8.4, 0, "python;sql;dsa"],
    ["2", "Ranbir Kumar", "it", 7.2, 1, "html;css;javascript;python"],
    ["3", "Rohan Gupta", "ece", 7.8, 0, "embedded;c;circuits"],
    ["4", "Kabir Singh", "mech", 6.3, 1, "autocad;excel"],
    ["5", "Neha Iyer", "civil", 5.8, 0, "autocad"],
    ["6", "Sneha Patel", "eee", 6.9, 2, "excel;circuits"],
]


def parse_list(text):
    """Split a ';'-separated string into a lowercase, de-duplicated list."""
    items = [item.strip().lower() for item in text.split(";") if item.strip()]
    return list(dict.fromkeys(items))


def join_list(items):
    """Join a list into a ';'-separated string for CSV storage."""
    return ";".join(items)


def read_csv(file_name):
    """Read a CSV file into a list of dicts; returns [] if it does not exist."""
    if not os.path.exists(file_name):
        return []
    with open(file_name, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return [{(k or "").strip().lower(): (v or "") for k, v in row.items()}
                for row in reader]


def write_csv(file_name, fields, rows):
    """Write a header row and data rows to a CSV file."""
    with open(file_name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)


def ensure_data_files():
    """Create the CSV files with sample data on first run."""
    if not os.path.exists(COMPANY_FILE):
        write_csv(COMPANY_FILE, COMPANY_FIELDS, SAMPLE_COMPANIES)
    if not os.path.exists(STUDENT_FILE):
        write_csv(STUDENT_FILE, STUDENT_FIELDS, SAMPLE_STUDENTS)


def load_students():
    """Load students from CSV, skipping corrupted rows."""
    students = []
    for row in read_csv(STUDENT_FILE):
        try:
            students.append({
                "roll_no": row["roll_no"].strip().upper(),
                "name": row["name"].strip(),
                "branch": row["branch"].strip().lower(),
                "cgpa": float(row["cgpa"]),
                "backlogs": int(row["backlogs"]),
                "skills": parse_list(row["skills"]),
            })
        except (KeyError, ValueError, AttributeError):
            print(f"Warning: skipped a corrupted row in {STUDENT_FILE}.")
    return students


def load_companies():
    """Load companies from CSV, skipping corrupted rows."""
    companies = []
    for row in read_csv(COMPANY_FILE):
        try:
            companies.append({
                "company": row["company"].strip(),
                "role": row["role"].strip(),
                "min_cgpa": float(row["min_cgpa"]),
                "branches": parse_list(row["branches"]),
                "max_backlogs": int(row["max_backlogs"]),
                "skills": parse_list(row["skills"]),
                "package": float(row["package_lpa"]),
            })
        except (KeyError, ValueError, AttributeError):
            print(f"Warning: skipped a corrupted row in {COMPANY_FILE}.")
    return companies


def save_students(students):
    """Persist the student list to CSV."""
    rows = [[s["roll_no"], s["name"], s["branch"], s["cgpa"], s["backlogs"],
             join_list(s["skills"])] for s in students]
    write_csv(STUDENT_FILE, STUDENT_FIELDS, rows)


def save_companies(companies):
    """Persist the company list to CSV."""
    rows = [[c["company"], c["role"], c["min_cgpa"], join_list(c["branches"]),
             c["max_backlogs"], join_list(c["skills"]), c["package"]]
            for c in companies]
    write_csv(COMPANY_FILE, COMPANY_FIELDS, rows)


def get_text(prompt):
    """Prompt until a non-empty string is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Try again.")


def get_number(prompt, low, high, as_int=False):
    """Prompt for a number in [low, high]; int if as_int else float."""
    while True:
        text = input(prompt).strip()
        try:
            value = int(text) if as_int else float(text)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if low <= value <= high:
            return value
        print(f"Value must be between {low} and {high}.")


def get_yes_no(prompt):
    """Prompt for a yes/no answer and return it as a bool."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def get_branch():
    """Prompt for a single valid branch."""
    print("Branches:", ", ".join(BRANCHES))
    while True:
        value = input("Branch: ").strip().lower()
        if value in BRANCHES:
            return value
        print("Invalid branch. Choose from the list.")


def get_branches():
    """Prompt for one or more valid branches."""
    print("Branches:", ", ".join(BRANCHES))
    while True:
        raw = input("Allowed branches (comma separated): ")
        chosen = list(dict.fromkeys(b.strip().lower() for b in raw.split(",")
                                    if b.strip()))
        if chosen and all(b in BRANCHES for b in chosen):
            return chosen
        print("Enter one or more valid branches from the list.")


def get_skills(prompt="Skills (comma separated, e.g. python,sql): "):
    """Prompt for one or more skills; returns a de-duplicated lowercase list."""
    while True:
        raw = input(prompt).replace(";", ",")
        skills = list(dict.fromkeys(s.strip().lower() for s in raw.split(",")
                                    if s.strip()))
        if skills:
            return skills
        print("Enter at least one skill.")


def find_student(students, roll_no):
    """Return the student with the given roll number, or None."""
    return next((s for s in students if s["roll_no"] == roll_no), None)


def check_eligibility(student, company):
    """Return (is_eligible, reasons) for a student/company pair."""
    reasons = []
    if student["cgpa"] < company["min_cgpa"]:
        reasons.append(f"CGPA {student['cgpa']} is below the required "
                       f"{company['min_cgpa']}")
    if student["branch"] not in company["branches"]:
        reasons.append(f"branch {student['branch'].upper()} is not allowed")
    if student["backlogs"] > company["max_backlogs"]:
        reasons.append(f"{student['backlogs']} backlogs exceed the limit of "
                       f"{company['max_backlogs']}")
    return len(reasons) == 0, reasons


def skill_match(student, company):
    """Return (percent matched, missing skills) for the company's requirements."""
    need = company["skills"]
    if not need:
        return 100.0, []
    missing = [skill for skill in need if skill not in student["skills"]]
    percent = (len(need) - len(missing)) / len(need) * 100
    return percent, missing


def calculate_score(student, company):
    """Return a 0-100 score: weighted skill match plus CGPA."""
    percent, _ = skill_match(student, company)
    cgpa_part = student["cgpa"] / 10 * 100
    return round(percent * SKILL_WEIGHT + cgpa_part * CGPA_WEIGHT, 1)


def get_matches(student, companies):
    """Split companies into ranked eligible matches and rejected ones with reasons."""
    eligible, rejected = [], []
    for company in companies:
        ok, reasons = check_eligibility(student, company)
        if ok:
            percent, missing = skill_match(student, company)
            eligible.append({"company": company,
                             "score": calculate_score(student, company),
                             "percent": percent,
                             "missing": missing})
        else:
            rejected.append((company, reasons))
    eligible.sort(key=lambda m: (m["score"], m["company"]["package"]),
                  reverse=True)
    return eligible, rejected


def count_skill_gaps(matches_list):
    """Count missing skills across matches; most frequent first."""
    gaps = {}
    for match in matches_list:
        for skill in match["missing"]:
            gaps[skill] = gaps.get(skill, 0) + 1
    return sorted(gaps.items(), key=lambda pair: (-pair[1], pair[0]))


# ---------------------------------------------------------------
# Student features
# ---------------------------------------------------------------
def add_student():
    """Collect student details, validate them, and save to CSV."""
    print("\n--- Add Student ---")
    students = load_students()
    while True:
        roll_no = get_text("Roll number: ").upper()
        if find_student(students, roll_no):
            print("This roll number already exists. Enter a different one.")
        else:
            break
    students.append({
        "roll_no": roll_no,
        "name": get_text("Name: "),
        "branch": get_branch(),
        "cgpa": get_number("CGPA (0-10): ", 0, 10),
        "backlogs": get_number("Number of backlogs (0-20): ", 0, 20, as_int=True),
        "skills": get_skills(),
    })
    save_students(students)
    print("Student saved successfully.")


def view_students():
    """Display all stored students in a table."""
    students = load_students()
    if not students:
        print("\nNo students added yet.")
        return
    name_width = max(len(s["name"]) for s in students) + 2
    name_width = max(name_width, 6)
    print(f"\n{'Roll No':<10}{'Name':<{name_width}}{'Branch':<8}{'CGPA':<7}"
          f"{'Backlogs':<10}Skills")
    print("-" * (10 + name_width + 25 + 20))
    for s in students:
        print(f"{s['roll_no']:<10}{s['name']:<{name_width}}{s['branch']:<8}"
              f"{s['cgpa']:<7}{s['backlogs']:<10}{', '.join(s['skills'])}")
    print(f"\nTotal students: {len(students)}")


def update_student():
    """Update one field of an existing student."""
    students = load_students()
    student = find_student(students, get_text("\nEnter roll number: ").upper())
    if student is None:
        print("Student not found.")
        return
    print(f"Updating {student['name']} ({student['roll_no']})")
    print("1. Name\n2. Branch\n3. CGPA\n4. Backlogs\n5. Skills")
    choice = input("Field to update: ").strip()
    if choice == "1":
        student["name"] = get_text("New name: ")
    elif choice == "2":
        student["branch"] = get_branch()
    elif choice == "3":
        student["cgpa"] = get_number("New CGPA (0-10): ", 0, 10)
    elif choice == "4":
        student["backlogs"] = get_number("New backlogs (0-20): ", 0, 20, as_int=True)
    elif choice == "5":
        student["skills"] = get_skills("New skills (comma separated): ")
    else:
        print("Invalid choice. Nothing changed.")
        return
    save_students(students)
    print("Student updated successfully.")


def delete_student():
    """Delete a student after confirmation."""
    students = load_students()
    student = find_student(students, get_text("\nEnter roll number: ").upper())
    if student is None:
        print("Student not found.")
        return
    if get_yes_no(f"Delete {student['name']} ({student['roll_no']})?"):
        students.remove(student)
        save_students(students)
        print("Student deleted.")
    else:
        print("Deletion cancelled.")


# ---------------------------------------------------------------
# Company features
# ---------------------------------------------------------------
def add_company():
    """Collect company details, validate them, and save to CSV."""
    print("\n--- Add Company ---")
    companies = load_companies()
    while True:
        name = get_text("Company name: ")
        role = get_text("Role: ")
        duplicate = any(c["company"].lower() == name.lower()
                        and c["role"].lower() == role.lower() for c in companies)
        if duplicate:
            print("This company and role already exist. Enter different details.")
        else:
            break
    companies.append({
        "company": name,
        "role": role,
        "min_cgpa": get_number("Minimum CGPA (0-10): ", 0, 10),
        "branches": get_branches(),
        "max_backlogs": get_number("Maximum backlogs allowed (0-20): ", 0, 20,
                                   as_int=True),
        "skills": get_skills("Required skills (comma separated): "),
        "package": get_number("Package in LPA (0-200): ", 0, 200),
    })
    save_companies(companies)
    print("Company saved successfully.")


def view_companies():
    """Display all stored companies in a table."""
    companies = load_companies()
    if not companies:
        print("\nNo companies available.")
        return
    print(f"\n{'No':<4}{'Company':<14}{'Role':<20}{'MinCGPA':<9}{'MaxBkl':<8}"
          f"{'LPA':<6}Branches | Skills")
    print("-" * 100)
    for i, c in enumerate(companies, start=1):
        print(f"{i:<4}{c['company']:<14}{c['role']:<20}{c['min_cgpa']:<9}"
              f"{c['max_backlogs']:<8}{c['package']:<6}"
              f"{', '.join(c['branches'])} | {', '.join(c['skills'])}")


def delete_company():
    """Delete a company after confirmation."""
    companies = load_companies()
    if not companies:
        print("\nNo companies available.")
        return
    view_companies()
    number = get_number("\nEnter company number to delete: ", 1, len(companies),
                        as_int=True)
    company = companies[number - 1]
    if get_yes_no(f"Delete {company['company']} - {company['role']}?"):
        companies.pop(number - 1)
        save_companies(companies)
        print("Company deleted.")
    else:
        print("Deletion cancelled.")


# ---------------------------------------------------------------
# Eligibility features
# ---------------------------------------------------------------
def check_student_eligibility():
    """Show ranked eligible companies, near misses and reasons for the rest."""
    students = load_students()
    companies = load_companies()
    student = find_student(students, get_text("\nEnter roll number: ").upper())
    if student is None:
        print("Student not found.")
        return
    if not companies:
        print("No companies available.")
        return

    eligible, rejected = get_matches(student, companies)

    print(f"\nResults for {student['name']} ({student['roll_no']}) | "
          f"{student['branch'].upper()} | CGPA {student['cgpa']} | "
          f"Backlogs {student['backlogs']}")

    print("\nELIGIBLE COMPANIES (best match first):")
    if not eligible:
        print("  None")
    for rank, m in enumerate(eligible, start=1):
        c = m["company"]
        line = (f"  {rank}. {c['company']} - {c['role']} | Score {m['score']}/100"
                f" | Skills {m['percent']:.0f}% | {c['package']} LPA")
        if m["missing"]:
            line += f" | Missing: {', '.join(m['missing'])}"
        print(line)

    print("\nNOT ELIGIBLE:")
    if not rejected:
        print("  None")
    for c, reasons in rejected:
        print(f"  {c['company']} - {c['role']}: {'; '.join(reasons)}")

    near_miss = [(c, r[0]) for c, r in rejected if len(r) == 1]
    if near_miss:
        print("\nALMOST ELIGIBLE (only one rule not satisfied):")
        for c, reason in near_miss:
            print(f"  {c['company']} - {c['role']}: {reason}")

    gaps = count_skill_gaps(eligible)
    if gaps:
        print("\nSKILLS TO LEARN TO IMPROVE YOUR CHANCES:")
        for skill, count in gaps[:5]:
            print(f"  {skill} (needed for {count} of your eligible companies)")


def best_candidates_for_company():
    """Rank all eligible students for one selected company."""
    students = load_students()
    companies = load_companies()
    if not companies or not students:
        print("\nNeed at least one company and one student.")
        return
    view_companies()
    number = get_number("\nEnter company number: ", 1, len(companies), as_int=True)
    company = companies[number - 1]

    ranked = []
    for s in students:
        ok, _ = check_eligibility(s, company)
        if ok:
            percent, missing = skill_match(s, company)
            ranked.append((calculate_score(s, company), percent, missing, s))
    ranked.sort(key=lambda item: item[0], reverse=True)

    print(f"\nBest candidates for {company['company']} - {company['role']}:")
    if not ranked:
        print("  No eligible students.")
        return
    for rank, (score, percent, missing, s) in enumerate(ranked, start=1):
        line = (f"  {rank}. {s['name']} ({s['roll_no']}) | Score {score}/100 | "
                f"Skills {percent:.0f}% | CGPA {s['cgpa']}")
        if missing:
            line += f" | Missing: {', '.join(missing)}"
        print(line)


# ---------------------------------------------------------------
# Analysis and report generation
# ---------------------------------------------------------------
def build_report(students, companies):
    """Return the placement analysis report as a list of text lines."""
    lines = ["=" * 60,
             "PLACEMENT ANALYSIS REPORT",
             "Generated: " + datetime.now().strftime("%d-%m-%Y %H:%M"),
             "=" * 60]

    all_matches = {}
    for s in students:
        eligible, _ = get_matches(s, companies)
        all_matches[s["roll_no"]] = eligible

    total = len(students)
    average = sum(s["cgpa"] for s in students) / total
    topper = max(students, key=lambda s: s["cgpa"])
    with_backlogs = sum(1 for s in students if s["backlogs"] > 0)
    placeable = sum(1 for s in students if all_matches[s["roll_no"]])

    lines += ["", "1. OVERVIEW",
              f"   Total students        : {total}",
              f"   Total companies       : {len(companies)}",
              f"   Average CGPA          : {average:.2f}",
              f"   Highest CGPA          : {topper['cgpa']} ({topper['name']})",
              f"   Students with backlogs: {with_backlogs}",
              f"   Eligible for >=1 company: {placeable} of {total} "
              f"({placeable / total * 100:.0f}%)"]

    lines += ["", "2. BRANCH-WISE SUMMARY",
              f"   {'Branch':<8}{'Students':<10}{'Avg CGPA':<10}Placeable"]
    for branch in BRANCHES:
        group = [s for s in students if s["branch"] == branch]
        if not group:
            continue
        avg = sum(s["cgpa"] for s in group) / len(group)
        ready = sum(1 for s in group if all_matches[s["roll_no"]])
        lines.append(f"   {branch.upper():<8}{len(group):<10}{avg:<10.2f}"
                     f"{ready}/{len(group)}")

    lines += ["", "3. ELIGIBLE STUDENTS PER COMPANY"]
    for c in companies:
        count = sum(1 for s in students
                    if check_eligibility(s, c)[0])
        label = f"{c['company']} ({c['role']})"
        lines.append(f"   {label:<34}{count:>3} {'#' * count}")

    lines += ["", "4. STUDENTS NOT ELIGIBLE FOR ANY COMPANY"]
    none_eligible = [s for s in students if not all_matches[s["roll_no"]]]
    if none_eligible:
        for s in none_eligible:
            lines.append(f"   {s['name']} ({s['roll_no']}) - "
                         f"{s['branch'].upper()}, CGPA {s['cgpa']}, "
                         f"{s['backlogs']} backlogs")
    else:
        lines.append("   None - every student is eligible for at least one company.")

    class_gaps = []
    for matches in all_matches.values():
        class_gaps.extend(matches)
    gaps = count_skill_gaps(class_gaps)
    lines += ["", "5. MOST COMMON SKILL GAPS (among eligible matches)"]
    if gaps:
        for skill, count in gaps[:5]:
            lines.append(f"   {skill:<14}{count:>3} {'#' * count}")
    else:
        lines.append("   No skill gaps found.")

    lines.append("")
    return lines


def placement_report():
    """Print the analysis report and optionally save it to a TXT file."""
    students = load_students()
    companies = load_companies()
    if not students or not companies:
        print("\nNeed at least one student and one company to build a report.")
        return
    lines = build_report(students, companies)
    print()
    for line in lines:
        print(line)
    if get_yes_no(f"Save this report to {REPORT_FILE}?"):
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"Report saved to {REPORT_FILE}.")


# ---------------------------------------------------------------
# Self-tests
# ---------------------------------------------------------------
def run_tests():
    """Run simple tests on the core logic and print PASS/FAIL for each."""
    student = {"roll_no": "T1", "name": "Test", "branch": "cse", "cgpa": 8.0,
               "backlogs": 0, "skills": ["python", "sql"]}
    easy = {"company": "A", "role": "R", "min_cgpa": 7.0,
            "branches": ["cse", "it"], "max_backlogs": 0,
            "skills": ["python", "sql"], "package": 5.0}
    strict = {"company": "B", "role": "R", "min_cgpa": 9.0,
              "branches": ["ece"], "max_backlogs": 0,
              "skills": ["python", "dsa"], "package": 9.0}
    no_skills = dict(easy, skills=[])
    backlog_student = dict(student, backlogs=2)

    tests = [
        ("Eligible student passes all rules",
         lambda: check_eligibility(student, easy) == (True, [])),
        ("Low CGPA and wrong branch give 2 reasons",
         lambda: len(check_eligibility(student, strict)[1]) == 2),
        ("Backlogs above limit are rejected",
         lambda: not check_eligibility(backlog_student, easy)[0]),
        ("Full skill match is 100 percent",
         lambda: skill_match(student, easy) == (100.0, [])),
        ("Partial skill match reports missing skill",
         lambda: skill_match(student, strict) == (50.0, ["dsa"])),
        ("Company with no skills gives 100 percent",
         lambda: skill_match(student, no_skills) == (100.0, [])),
        ("Score is 60% skill + 40% CGPA",
         lambda: calculate_score(student, easy) == 92.0),
        ("Ranking puts eligible company first",
         lambda: get_matches(student, [strict, easy])[0][0]["company"] is easy),
        ("parse_list removes blanks and duplicates",
         lambda: parse_list("Python;;sql;python") == ["python", "sql"]),
    ]

    passed = 0
    print("\n--- Self-tests ---")
    for name, test in tests:
        try:
            result = test()
        except Exception:
            result = False
        print(f"  [{'PASS' if result else 'FAIL'}] {name}")
        passed += result
    print(f"{passed}/{len(tests)} tests passed.")


# ---------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------
MENU = [
    ("Add student", add_student),
    ("View all students", view_students),
    ("Update student", update_student),
    ("Delete student", delete_student),
    ("Add company", add_company),
    ("View all companies", view_companies),
    ("Delete company", delete_company),
    ("Check eligibility of a student", check_student_eligibility),
    ("Best candidates for a company", best_candidates_for_company),
    ("Placement analysis report", placement_report),
    ("Run self-tests", run_tests),
]


def main():
    ensure_data_files()
    while True:
        print("\n===== PLACEMENT ELIGIBILITY MATCHER =====")
        for number, (label, _) in enumerate(MENU, start=1):
            print(f"{number}. {label}")
        print(f"{len(MENU) + 1}. Exit")
        choice = input("Enter choice: ").strip()

        if choice == str(len(MENU) + 1):
            print("Goodbye!")
            break
        if choice.isdigit() and 1 <= int(choice) <= len(MENU):
            MENU[int(choice) - 1][1]()
        else:
            print(f"Invalid choice. Enter 1-{len(MENU) + 1}.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
