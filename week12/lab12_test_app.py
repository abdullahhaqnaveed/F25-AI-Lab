"""Quick checks for the Lab 12 Flask app using Flask's test client."""
from lab12_flask_app import app

client = app.test_client()

home = client.get("/")
print("GET / status:", home.status_code)

good = client.post("/", data={
    "study_hours_per_day": "6", "attendance_percent": "90",
    "previous_marks": "75", "sleep_hours": "7",
    "assignments_completed": "9", "department": "BSAI",
})
print("Valid input status:", good.status_code)
print("Valid input shows prediction:", b"Predicted final marks" in good.data)

bad = client.post("/", data={
    "study_hours_per_day": "six", "attendance_percent": "90",
    "previous_marks": "75", "sleep_hours": "7",
    "assignments_completed": "9", "department": "BSAI",
})
print("Invalid input status:", bad.status_code)
print("Invalid input shows error:", b"Invalid input" in bad.data)

out_of_range = client.post("/", data={
    "study_hours_per_day": "6", "attendance_percent": "150",
    "previous_marks": "75", "sleep_hours": "7",
    "assignments_completed": "9", "department": "BSAI",
})
print("Out-of-range attendance shows error:", b"Invalid input" in out_of_range.data)
