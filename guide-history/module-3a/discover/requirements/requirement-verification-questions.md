# Requirement Verification Questions - Module 3a

## Question 1: Date sorting for "newest first"
When returning claims "newest first", which date field should be used for sorting?

A. `expense_date` (the date the expense occurred)  
B. `submitted_on` (the date the claim was submitted)  
C. Either is fine, pick one  
D. Other (please describe)

**Recommended: B** - Submitted date reflects when the claim entered the system, which is usually more relevant to employees checking their claim status.

[Answer]:A

---

## Question 2: Empty result when employee has no claims
If an employee exists but has no claims, what should the tool return?

A. An empty JSON list `[]`  
B. A JSON object with a message like `{"message": "No claims found"}`  
C. Raise an error saying no claims exist  
D. Other (please describe)

**Recommended: A** - An empty list is simplest and consistent with how data queries work. The agent calling the tool can explain "you have no claims" to the user.

[Answer]:A

---

## Question 3: Unknown employee (not in employees.csv)
If the asker_id doesn't match any employee, what should happen?

A. Return an empty list `[]` (same as an employee with no claims)  
B. Raise an error saying the employee is unknown  
C. Log a warning but return an empty list  
D. Other (please describe)

**Recommended: A** - Return an empty list. The test expects this behavior (`test_an_unknown_employee_gets_no_claims`). Security-wise, not distinguishing between "employee exists with no claims" and "employee doesn't exist" prevents information leakage.

[Answer]:Raise an error saying the employee is unknown,such as "No asker_id provided in request metadata". and also that authentication is required.

---

## Question 4: Logging level for tool calls
What should be logged when the tool is called successfully?

A. Nothing (silent success)  
B. Info level: who called it and how many claims were returned  
C. Debug level only  
D. Other (please describe)

**Recommended: B** - Follow the pattern from `search_handbook` which logs at info level. This helps with auditing and debugging.

[Answer]:B

---

## Assumptions

I'm assuming:

1. **All CSV fields are returned** - The tool will return all columns from expense_claims.csv for each claim, as JSON objects in a list.

2. **CSV file location** - The file is at `data/expense_claims.csv` relative to the project root, same level as server.py's parent folder.

3. **Date format is preserved** - Dates in the CSV are already in YYYY-MM-DD format and will be returned as-is.

4. **Amount field is numeric in CSV** - The CSV amount is a number (not a string with currency symbol), and will be returned as a number. The tool description will clarify it's in rupees.

5. **Empty string fields stay as-is** - Fields like `decided_by` can be empty; they'll be returned as empty strings in the JSON.

6. **CSV encoding is UTF-8** - Standard for modern CSVs.

Please confirm these assumptions are correct, or let me know what needs to change.
