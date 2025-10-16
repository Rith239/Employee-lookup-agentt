import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add current and parent directories for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(current_dir)
sys.path.append(project_root)

# Import local agent module
from employee_lookup_agent import EmployeeLookupAgent

app = FastAPI(
    title="Employee Lookup API",
    description="API for employee data lookup with purchase policy details",
)

# CORS config to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust to frontend domain for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = EmployeeLookupAgent(use_builtin=True)

class LookupRequest(BaseModel):
    email: str
    dataSource: str

@app.post("/api/employee-lookup")
def employee_lookup(req: LookupRequest):
    agent.use_builtin = req.dataSource.lower() != "excel"
    agent.employee_df = agent.load_employee_database()

    result = agent.lookup_employee(req.email)
    if not result:
        return {"status": "error", "message": "Employee not found"}

    policy = agent.get_policy(result["employee_level"])

    # Include designation if it exists in result, else fallback placeholder
    designation = result.get("designation") or result.get("department") or "N/A"

    return {
        "status": "success",
        "employee_name": result["name"],
        "employee_id": result["employee_id"],
        "employee_email": result["email_id"],
        "department": result["department"],
        "designation": designation,
        "employee_level": result["employee_level"],
        "purchase_limit": policy["purchase_limit"],
        "approved_items": policy["approved_items"],
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
