"""
Lab 8 - Student Campus Guide (Mid-Term Integrated Practical)
Same idea as Lab 7, written cleaner: query in, service detected,
BFS route on the campus map, response with office timings.
"""
import re
from collections import deque

SERVICES = {
    "Admission Office": {
        "keywords": ["admission", "apply", "enroll", "registration", "register"],
        "timing": "9 AM - 4 PM",
        "info": "New admissions and semester registration are handled here.",
    },
    "Library": {
        "keywords": ["library", "book", "borrow", "journal"],
        "timing": "8 AM - 8 PM",
        "info": "Book issue/return and reading hall.",
    },
    "IT Helpdesk": {
        "keywords": ["wifi", "password", "lms", "email", "portal"],
        "timing": "9 AM - 5 PM",
        "info": "LMS, portal and Wi-Fi account problems.",
    },
    "Finance Office": {
        "keywords": ["fee", "challan", "payment", "scholarship"],
        "timing": "9 AM - 3 PM",
        "info": "Fee payment, challans and scholarship queries.",
    },
    "Examination Office": {
        "keywords": ["exam", "result", "datesheet", "transcript"],
        "timing": "9 AM - 4 PM",
        "info": "Results, datesheets and transcripts.",
    },
}

CAMPUS_MAP = {
    "Main Gate": ["Admission Office", "Library"],
    "Admission Office": ["Main Gate", "Finance Office"],
    "Library": ["Main Gate", "IT Helpdesk"],
    "IT Helpdesk": ["Library", "Examination Office"],
    "Finance Office": ["Admission Office", "Examination Office"],
    "Examination Office": ["Finance Office", "IT Helpdesk"],
}


def clean_tokens(query):
    return re.sub(r"[^a-z0-9 ]", " ", query.lower()).split()


def detect_service(tokens):
    best_service, best_hits = None, 0
    for service, details in SERVICES.items():
        hits = sum(1 for word in tokens if word in details["keywords"])
        if hits > best_hits:
            best_service, best_hits = service, hits
    return best_service


def shortest_route(start, goal):
    queue = deque([[start]])
    visited = {start}
    while queue:
        path = queue.popleft()
        if path[-1] == goal:
            return path
        for nxt in CAMPUS_MAP[path[-1]]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(path + [nxt])
    return []


def guide_student(query):
    print(f"Query: {query}")
    service = detect_service(clean_tokens(query))
    if service is None:
        print("Guide: I am not sure about this. Please ask at the Main Gate desk.\n")
        return
    route = shortest_route("Main Gate", service)
    print(f"Go to: {service} ({SERVICES[service]['timing']})")
    print("Route: " + " -> ".join(route))
    print(f"Info: {SERVICES[service]['info']}\n")


if __name__ == "__main__":
    queries = [
        "I want to apply for admission in BSAI",
        "My LMS password is not working",
        "When will the exam result and transcript be available?",
        "Is there a bus to the city centre?",
    ]
    for query in queries:
        guide_student(query)
