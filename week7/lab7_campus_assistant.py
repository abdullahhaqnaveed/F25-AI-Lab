"""
Lab 7 - Campus Support Assistant (Revision of Labs 1-6)
Student query -> tokenize -> keyword rule -> service -> BFS route.
"""
import re
from collections import deque

# Each service and the words that point to it (rule-based, Lab 1 idea)
SERVICE_KEYWORDS = {
    "Registration Office": ["register", "registration", "admission", "enroll", "semester"],
    "Library": ["library", "book", "books", "borrow", "return"],
    "IT Support": ["wifi", "internet", "password", "lms", "computer", "login"],
    "Accounts Office": ["fee", "fees", "payment", "challan", "dues"],
    "Exam Office": ["exam", "exams", "result", "results", "datesheet", "paper"],
}

# Campus map: which location is connected to which (Lab 3 graph idea)
CAMPUS_GRAPH = {
    "Helpdesk": ["Registration Office", "Library", "Accounts Office"],
    "Registration Office": ["Helpdesk", "Exam Office"],
    "Library": ["Helpdesk", "IT Support"],
    "IT Support": ["Library"],
    "Accounts Office": ["Helpdesk", "Exam Office"],
    "Exam Office": ["Registration Office", "Accounts Office"],
}

GUIDANCE = {
    "Registration Office": "Take your student card and previous semester result card.",
    "Library": "Carry your library card. Books are issued for 14 days.",
    "IT Support": "Bring your student ID. LMS password resets are done at the desk.",
    "Accounts Office": "Bring your fee challan copy for any payment query.",
    "Exam Office": "Bring your roll number slip for result or datesheet queries.",
}


def tokenize(query):
    # Lab 6 idea: lower case, remove punctuation, split into words
    cleaned = re.sub(r"[^a-z0-9 ]", " ", query.lower())
    return cleaned.split()


def find_service(tokens):
    for service, keywords in SERVICE_KEYWORDS.items():
        for word in tokens:
            if word in keywords:
                return service
    return None


def bfs_route(start, goal):
    # Breadth-first search: explores level by level, so the first
    # route found uses the fewest steps.
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        current = path[-1]
        if current == goal:
            return path
        for neighbour in CAMPUS_GRAPH[current]:
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(path + [neighbour])
    return None


def answer_query(query):
    print(f"Student: {query}")
    tokens = tokenize(query)
    print(f"Tokens: {tokens}")
    service = find_service(tokens)
    if service is None:
        print("Assistant: Sorry, I could not understand your problem.")
        print("Please visit the Helpdesk and explain it there.\n")
        return
    route = bfs_route("Helpdesk", service)
    print(f"Assistant: Your problem belongs to the {service}.")
    print("Route: " + " -> ".join(route))
    print(f"Note: {GUIDANCE[service]}\n")


if __name__ == "__main__":
    test_queries = [
        "How can I register for the next semester?",
        "I forgot my LMS password and cannot login",
        "Where do I pay my fee challan?",
        "What is the canteen menu today?",
    ]
    for q in test_queries:
        answer_query(q)
