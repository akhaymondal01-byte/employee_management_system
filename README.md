# Employee Management System

A Python-based Employee Management System developed using Tkinter and JSON for managing employee information and basic HR activities.

## Project Overview

The Employee Management System provides a graphical interface for managing employee records, departments, attendance, leave applications and salary information.

The system provides separate dashboards for administrators, HR and employees.

## Admin and HR Features

- Login and logout
- Add new employees
- Update employee information
- View employee profiles
- Deactivate employee records
- Manage departments and designations
- Record employee attendance
- Review leave applications
- Manage salary information
- Generate CSV reports
- Manage user accounts according to assigned permissions

## Employee Features

- Login and logout
- View personal profile
- View attendance records
- Apply for leave
- Check leave application status
- View salary information
- Update permitted contact information

## Technologies Used

- Python
- Tkinter
- JSON
- Datetime
- OS
- CSV

## Project Structure

```text
Employee-Management-System/
├── main/
│   └── employee_management.py
├── Data/
│   └── employee_management.json
├── report/
├── README.md
└── .gitignore
```

## Requirements

- Python 3
- Tkinter
- No external packages required

## How to Run

1. Download or clone the repository.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Run the following command:

```bash
python main/employee_management.py
```

5. Log in using an available account or complete the initial administrator setup.

## Python Concepts Demonstrated

- Variables and data types
- Conditional statements
- Loops
- Lists and dictionaries
- Classes and objects
- User-defined functions
- File handling
- Exception handling
- Graphical user interface
- Date and time operations

## Data Storage

Employee records are stored in a JSON file. If the JSON file is missing, the program automatically creates a new one.

## Report Generation

The system supports CSV reports for employee records, attendance, leave applications and salary information.

## Important Notes

- This project is developed for educational purposes.
- Employee records are fictional demonstration data.
- Demonstration passwords should not be used for real accounts.
- No external database is required.

## Future Improvements

- Database integration
- Secure password storage
- Improved graphical interface
- Monthly attendance summaries
- Salary slip generation

## Academic Information

- Programme: Bachelor of Computer Applications (BCA)
- Semester: III
- Institution: Brainware University
- Academic Session: 2026–2027