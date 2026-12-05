
from pprint import pprint

from backend.ai_engine.task_understanding import (
    understand_farmer_task,
)


questions = [
    "What is today's tomato price in Chikkaballapur, Karnataka?",
    "What will the weather be tomorrow in Bagepalli?",
    "My tomato plants have yellow leaves. What should I do?",
]

for question in questions:
    print("\nFarmer question:", question)

    try:
        result = understand_farmer_task(question)
        pprint(result)

    except Exception as error:
        print("ERROR:", error)
