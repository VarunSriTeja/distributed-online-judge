import requests

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin123"


PROBLEMS = [
    {
        "problem": {
            "title": "Add Two Numbers",
            "slug": "add-two-numbers",
            "difficulty": "EASY",
            "statement": "Given two integers a and b, print their sum.",
            "input_format": "Two space-separated integers a and b.",
            "output_format": "Print a single integer, the sum of a and b.",
            "constraints": "-10^9 <= a, b <= 10^9",
            "sample_input": "2 3",
            "sample_output": "5",
        },
        "testcases": [
            {"input_data": "2 3", "expected_output": "5", "is_sample": True, "is_hidden": False},
            {"input_data": "10 20", "expected_output": "30", "is_sample": False, "is_hidden": True},
            {"input_data": "-5 7", "expected_output": "2", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Maximum of Three Numbers",
            "slug": "maximum-of-three-numbers",
            "difficulty": "EASY",
            "statement": "Given three integers a, b, and c, print the maximum among them.",
            "input_format": "Three space-separated integers a, b, and c.",
            "output_format": "Print a single integer, the maximum of the three numbers.",
            "constraints": "-10^9 <= a, b, c <= 10^9",
            "sample_input": "3 7 5",
            "sample_output": "7",
        },
        "testcases": [
            {"input_data": "3 7 5", "expected_output": "7", "is_sample": True, "is_hidden": False},
            {"input_data": "10 2 8", "expected_output": "10", "is_sample": False, "is_hidden": True},
            {"input_data": "-5 -2 -9", "expected_output": "-2", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Even or Odd",
            "slug": "even-or-odd",
            "difficulty": "EASY",
            "statement": "Given an integer n, print EVEN if it is even, otherwise print ODD.",
            "input_format": "A single integer n.",
            "output_format": "Print EVEN or ODD.",
            "constraints": "-10^9 <= n <= 10^9",
            "sample_input": "4",
            "sample_output": "EVEN",
        },
        "testcases": [
            {"input_data": "4", "expected_output": "EVEN", "is_sample": True, "is_hidden": False},
            {"input_data": "7", "expected_output": "ODD", "is_sample": False, "is_hidden": True},
            {"input_data": "0", "expected_output": "EVEN", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Factorial",
            "slug": "factorial",
            "difficulty": "EASY",
            "statement": "Given a non-negative integer n, print n factorial.",
            "input_format": "A single integer n.",
            "output_format": "Print n!.",
            "constraints": "0 <= n <= 12",
            "sample_input": "5",
            "sample_output": "120",
        },
        "testcases": [
            {"input_data": "5", "expected_output": "120", "is_sample": True, "is_hidden": False},
            {"input_data": "0", "expected_output": "1", "is_sample": False, "is_hidden": True},
            {"input_data": "7", "expected_output": "5040", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Reverse a String",
            "slug": "reverse-a-string",
            "difficulty": "EASY",
            "statement": "Given a string s, print the reverse of the string.",
            "input_format": "A single line containing string s.",
            "output_format": "Print the reversed string.",
            "constraints": "1 <= length of s <= 1000",
            "sample_input": "hello",
            "sample_output": "olleh",
        },
        "testcases": [
            {"input_data": "hello", "expected_output": "olleh", "is_sample": True, "is_hidden": False},
            {"input_data": "judge", "expected_output": "egduj", "is_sample": False, "is_hidden": True},
            {"input_data": "a", "expected_output": "a", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Count Vowels",
            "slug": "count-vowels",
            "difficulty": "EASY",
            "statement": "Given a lowercase string s, count the number of vowels in it.",
            "input_format": "A single lowercase string s.",
            "output_format": "Print the number of vowels.",
            "constraints": "1 <= length of s <= 1000",
            "sample_input": "education",
            "sample_output": "5",
        },
        "testcases": [
            {"input_data": "education", "expected_output": "5", "is_sample": True, "is_hidden": False},
            {"input_data": "rhythm", "expected_output": "0", "is_sample": False, "is_hidden": True},
            {"input_data": "aeiou", "expected_output": "5", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Array Sum",
            "slug": "array-sum",
            "difficulty": "EASY",
            "statement": "Given an array of n integers, print the sum of all elements.",
            "input_format": "First line contains n. Second line contains n space-separated integers.",
            "output_format": "Print the sum of the array.",
            "constraints": "1 <= n <= 10^5, -10^9 <= ai <= 10^9",
            "sample_input": "5\n1 2 3 4 5",
            "sample_output": "15",
        },
        "testcases": [
            {"input_data": "5\n1 2 3 4 5", "expected_output": "15", "is_sample": True, "is_hidden": False},
            {"input_data": "3\n-1 -2 -3", "expected_output": "-6", "is_sample": False, "is_hidden": True},
            {"input_data": "1\n100", "expected_output": "100", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Palindrome Check",
            "slug": "palindrome-check",
            "difficulty": "EASY",
            "statement": "Given a string s, print YES if it is a palindrome, otherwise print NO.",
            "input_format": "A single string s.",
            "output_format": "Print YES or NO.",
            "constraints": "1 <= length of s <= 1000",
            "sample_input": "racecar",
            "sample_output": "YES",
        },
        "testcases": [
            {"input_data": "racecar", "expected_output": "YES", "is_sample": True, "is_hidden": False},
            {"input_data": "hello", "expected_output": "NO", "is_sample": False, "is_hidden": True},
            {"input_data": "madam", "expected_output": "YES", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Second Largest",
            "slug": "second-largest",
            "difficulty": "MEDIUM",
            "statement": "Given n distinct integers, print the second largest integer.",
            "input_format": "First line contains n. Second line contains n distinct integers.",
            "output_format": "Print the second largest integer.",
            "constraints": "2 <= n <= 10^5",
            "sample_input": "5\n4 1 7 3 9",
            "sample_output": "7",
        },
        "testcases": [
            {"input_data": "5\n4 1 7 3 9", "expected_output": "7", "is_sample": True, "is_hidden": False},
            {"input_data": "4\n10 20 30 40", "expected_output": "30", "is_sample": False, "is_hidden": True},
            {"input_data": "2\n-5 -1", "expected_output": "-5", "is_sample": False, "is_hidden": True},
        ],
    },
    {
        "problem": {
            "title": "Balanced Parentheses",
            "slug": "balanced-parentheses",
            "difficulty": "MEDIUM",
            "statement": "Given a string containing only parentheses characters '(' and ')', print YES if it is balanced, otherwise print NO.",
            "input_format": "A single string s containing only '(' and ')'.",
            "output_format": "Print YES or NO.",
            "constraints": "1 <= length of s <= 10^5",
            "sample_input": "(()())",
            "sample_output": "YES",
        },
        "testcases": [
            {"input_data": "(()())", "expected_output": "YES", "is_sample": True, "is_hidden": False},
            {"input_data": "(()", "expected_output": "NO", "is_sample": False, "is_hidden": True},
            {"input_data": ")(", "expected_output": "NO", "is_sample": False, "is_hidden": True},
        ],
    },
]


def login_admin():
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def create_problem(token, payload):
    response = requests.post(
        f"{BASE_URL}/admin/problems",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=10,
    )

    if response.status_code == 400 and "already" in response.text.lower():
        print(f"Skipping existing problem: {payload['slug']}")
        existing = requests.get(f"{BASE_URL}/problems/{payload['slug']}", timeout=10)
        existing.raise_for_status()
        return existing.json()["id"]

    response.raise_for_status()
    data = response.json()
    print(f"Created problem: {data['id']} - {data['slug']}")
    return data["id"]


def add_testcase(token, problem_id, payload):
    response = requests.post(
        f"{BASE_URL}/admin/problems/{problem_id}/testcases",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
        timeout=10,
    )
    response.raise_for_status()


def main():
    token = login_admin()

    for item in PROBLEMS:
        problem_id = create_problem(token, item["problem"])
        for testcase in item["testcases"]:
            add_testcase(token, problem_id, testcase)
        print(f"Added {len(item['testcases'])} test cases for {item['problem']['slug']}")

    print("Done seeding problems.")


if __name__ == "__main__":
    main()

