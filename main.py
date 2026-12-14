
from workflow import app

requirement = """
Build an e-commerce REST API using FastAPI.

It should support:
- User registration and login
- Secure JWT authentication
- Product management
- Shopping cart
- Order creation and checkout
"""

print("\n===== AUTONOMOUS AI DEVELOPMENT TEAM =====")

result = app.invoke({
    "requirement": requirement
})

print("\n===== PROJECT PLAN =====")
print(result["project_plan"])

print("\n===== ARCHITECTURE =====")
print(result["architecture"])

print("\n===== GENERATED CODE =====")
print(result["developer_code"])

print("\n===== GENERATED TESTS =====")
print(result["test_code"])

print("\n===== CODE REVIEW =====")
print(result["review"])

print("\n===== WORKFLOW COMPLETED =====")
