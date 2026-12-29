"""Quick checks for the Lab 13 Flask app using Flask's test client."""
from lab13_flask_app import app

client = app.test_client()
print("GET / status:", client.get("/").status_code)

first_class_woman = client.post("/", data={
    "Pclass": "1", "Sex": "female", "Age": "28", "SibSp": "0",
    "Parch": "0", "Fare": "90", "Embarked": "S",
})
print("First-class female passenger:", 
      "SURVIVE" in first_class_woman.data.decode())

third_class_man = client.post("/", data={
    "Pclass": "3", "Sex": "male", "Age": "35", "SibSp": "0",
    "Parch": "0", "Fare": "8", "Embarked": "S",
})
print("Third-class male passenger response ok:",
      b"Prediction" in third_class_man.data)

bad = client.post("/", data={
    "Pclass": "3", "Sex": "male", "Age": "old", "SibSp": "0",
    "Parch": "0", "Fare": "8", "Embarked": "S",
})
print("Invalid age shows error:", b"Invalid input" in bad.data)
