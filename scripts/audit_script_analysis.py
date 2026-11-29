"""
Audit Script Analysis: Inspects scripts/test_phase7_staging_workflow.py
Classifies each of the 28 steps into:
- Real HTTP / Real local service
- Direct Python function execution
- Database integration
- Mocked / Simulated
"""
import re
import ast

with open('scripts/test_phase7_staging_workflow.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Step regex
pattern = r'step\((\d+),\s*["\']([^"\']+)["\']\)'
matches = list(re.finditer(pattern, code))

print(f"Total steps found: {len(matches)}")

step_details = []
for i, match in enumerate(matches):
    step_num = int(match.group(1))
    step_name = match.group(2)
    start_pos = match.end()
    end_pos = matches[i+1].start() if i+1 < len(matches) else len(code)
    step_body = code[start_pos:end_pos].strip()
    
    # Classify step
    classification = "Unknown"
    characteristics = []
    
    if "client.get(" in step_body or "client.post(" in step_body:
        characteristics.append("In-memory TestClient ASGI call")
    if "engine.generate(" in step_body:
        characteristics.append("Real TimetableEngine execution")
    if "engine.repair(" in step_body:
        characteristics.append("Real Engine Repair execution")
    if "validator.validate(" in step_body:
        characteristics.append("Real TimetableValidator execution")
    if "test-token" in step_body or "mock" in step_body.lower() or "fake" in step_body.lower():
        characteristics.append("Simulated / Fake auth or mock data")
    if "timetable_version[" in step_body and "=" in step_body:
        characteristics.append("In-memory dictionary mutation (state simulation)")
    if "export_dataset" in step_body or "export" in step_body.lower() and "client" not in step_body:
        characteristics.append("In-memory export data structure inspection")
        
    print(f"Step {step_num:02d}: {step_name}")
    print(f"  Traits: {', '.join(characteristics) if characteristics else 'Python logic / data setup'}")
