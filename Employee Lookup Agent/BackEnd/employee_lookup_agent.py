from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import json
import re

# -----------------------------
# Employee & Policy Data
# -----------------------------
employee_data = {
    'email_id': [
        'john.doe@abc-company.com',
        'mary.smith@abc-company.com',
        'kevin.brown@abc-company.com',
        'amanda.tan@abc-company.com',
        'rakesh.patel@abc-company.com'
    ],
    'employee_id': ['EMP001', 'EMP002', 'EMP003', 'EMP004', 'EMP005'],
    'name': ['John Doe', 'Mary Smith', 'Kevin Brown', 'Amanda Tan', 'Rakesh Patel'],
    'designation': ['Senior Consultant', 'Engineering Manager', 'Software Engineer', 'Lead Consultant', 'Associate Consultant'],
    'employee_level': ['Senior IC', 'Manager', 'IC', 'Senior IC', 'IC'],
    'department': ['IT', 'Engineering', 'IT', 'Operations', 'Finance']
}

policy_data = {
    'Manager': {
        'purchase_limit': 10000,
        'approved_items': [
            'Apple MacBook (any model approved by IT)',
            'Company Car',
            'Vehicle lease',
            'Insurance',
            'Regular servicing and maintenance'
        ]
    },
    'Senior IC': {
        'purchase_limit': 10000,
        'approved_items': [
            'Apple MacBook for development and engineering',
            'Company Car (with business justification and approval)'
        ]
    },
    'IC': {
        'purchase_limit': 3000,
        'approved_items': [
            'Lenovo Laptop (standard specification)'
        ]
    }
}

# -----------------------------
# Lookup Logic (Class)
# -----------------------------
class EmployeeLookupAgent:
    def __init__(self, excel_file='Employee_data.xlsx', use_builtin=True):
        self.excel_file = excel_file
        self.use_builtin = use_builtin
        self.employee_df = self.load_employee_database()

    def load_employee_database(self):
        if self.use_builtin:
            return pd.DataFrame(employee_data)
        try:
            return pd.read_excel(self.excel_file)
        except Exception:
            return pd.DataFrame(employee_data)

    def validate_email(self, email):
        return re.match(r"[^@]+@[^@]+\.[^@]+", email)

    def lookup_employee(self, email):
        df = self.employee_df
        employee = df[df['email_id'].str.lower() == email.lower()]
        if employee.empty:
            return None
        return employee.iloc[0].to_dict()

    def get_policy(self, employee_level):
        return policy_data.get(employee_level, None)


# -----------------------------
# FastAPI Setup
# -----------------------------
app = FastAPI()
lookup_agent = EmployeeLookupAgent(use_builtin=True)

# Allow frontend access (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or restrict to ["http://127.0.0.1:5500"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Employee Lookup API is running ✅"}

@app.post("/api/employee-lookup")
async def employee_lookup(request: Request):
    data = await request.json()
    email = data.get("email")
    data_source = data.get("dataSource", "Built-in")

    # Validate email
    if not email or not lookup_agent.validate_email(email):
        return {"status": "error", "message": "Invalid email format."}

    # Lookup employee
    employee = lookup_agent.lookup_employee(email)
    if not employee:
        return {"status": "error", "message": f"No employee found with email '{email}'."}

    # Get policy
    policy = lookup_agent.get_policy(employee["employee_level"])
    if not policy:
        return {"status": "error", "message": f"No policy found for level '{employee['employee_level']}'."}

    result = {
        "status": "success",
        "employee_email": email,
        "employee_name": employee["name"],
        "employee_id": employee["employee_id"],
        "department": employee["department"],
        "designation": employee["designation"],
        "employee_level": employee["employee_level"],
        "purchase_limit": policy["purchase_limit"],
        "approved_items": policy["approved_items"],
    }

    # Save JSON locally
    filename = f"employee_lookup_result_{employee['employee_id']}.json"
    with open(filename, "w") as f:
        json.dump(result, f, indent=2)

    return result
