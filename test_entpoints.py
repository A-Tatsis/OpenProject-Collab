import requests
import random

BASE_URL = "http://127.0.0.1:8000"

# ---------------------------------------------------------
# Generate a random user
# ---------------------------------------------------------
def generate_user():
    rand = random.randint(1000, 9999)
    username = f"testuser_{rand}"
    email = f"user_{rand}@example.com"
    password = f"Pa55_{rand}!"
    return username, email, password


# ---------------------------------------------------------
# 1. REGISTER USER
# ---------------------------------------------------------
def register_user(username, email, password):
    url = f"{BASE_URL}/api/users/register/"
    data = {
        "first_name": "Auto",
        "last_name": "User",
        "email": email,
        "age": 25,
        "country": "USA",
        "residence": "NY",
        "username": username,
        "password": password,
    }
    res = requests.post(url, json=data)
    print("REGISTER:", res.status_code, res.json())
    return res.status_code == 201


# ---------------------------------------------------------
# 2. LOGIN USER
# ---------------------------------------------------------
def login(username, password):
    url = f"{BASE_URL}/api/token/"
    res = requests.post(url, json={"username": username, "password": password})
    print("LOGIN:", res.status_code, res.json())

    return res.json().get("access")


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------
# 3. GET USER SKILLS
# ---------------------------------------------------------
def get_skills(token):
    url = f"{BASE_URL}/api/users/skills/"
    res = requests.get(url, headers=auth_header(token))
    print("GET SKILLS:", res.status_code, res.json())


# ---------------------------------------------------------
# 4. ADD SKILL
# ---------------------------------------------------------
def add_skill(token, name):
    url = f"{BASE_URL}/api/users/skills/add/"
    res = requests.post(url, json={"name": name}, headers=auth_header(token))
    print("ADD SKILL:", res.status_code, res.json())


# ---------------------------------------------------------
# 5. REMOVE SKILL
# ---------------------------------------------------------
def remove_skill(token, name):
    url = f"{BASE_URL}/api/users/skills/remove/"
    res = requests.post(url, json={"name": name}, headers=auth_header(token))
    print("REMOVE SKILL:", res.status_code, res.json())


# ---------------------------------------------------------
# 6. CREATE PROJECT
# ---------------------------------------------------------
def create_project(token):
    url = f"{BASE_URL}/api/projects/create/"
    data = {
        "project_name": "API Test Project",
        "description": "This is only a test",
        "maximum_collaborators": 2
    }
    res = requests.post(url, json=data, headers=auth_header(token))
    print("CREATE PROJECT:", res.status_code, res.json())
    return res.json().get("id")


# ---------------------------------------------------------
# 7. LIST OPEN PROJECTS
# ---------------------------------------------------------
def list_open_projects(token):
    url = f"{BASE_URL}/api/projects/open/"
    res = requests.get(url, headers=auth_header(token))
    print("OPEN PROJECTS:", res.status_code, res.json())


# ---------------------------------------------------------
# 8. EXPRESS INTEREST
# ---------------------------------------------------------
def express_interest(token, project_id):
    url = f"{BASE_URL}/api/projects/{project_id}/interest/"
    res = requests.post(url, headers=auth_header(token))
    print("EXPRESS INTEREST:", res.status_code)


# ---------------------------------------------------------
# 9. ACCEPT INTEREST
# ---------------------------------------------------------
def accept_interest(token, project_id, username):
    url = f"{BASE_URL}/api/projects/{project_id}/interest/{username}/accept/"
    res = requests.post(url, headers=auth_header(token))
    print("ACCEPT INTEREST:", res.status_code, res.json())


# ---------------------------------------------------------
# 10. COMPLETE PROJECT
# ---------------------------------------------------------
def complete_project(token, project_id):
    url = f"{BASE_URL}/api/projects/{project_id}/complete/"
    res = requests.post(url, headers=auth_header(token))
    print("COMPLETE PROJECT:", res.status_code, res.json())


# ---------------------------------------------------------
# 11. DELETE PROJECT
# ---------------------------------------------------------
def delete_project(token, project_id):
    url = f"{BASE_URL}/api/projects/{project_id}/delete/"
    res = requests.delete(url, headers=auth_header(token))
    print("DELETE PROJECT:", res.status_code, res.text)


# ---------------------------------------------------------
# 12. USER STATISTICS
# ---------------------------------------------------------
def get_user_stats(token):
    url = f"{BASE_URL}/api/users/stats/"
    res = requests.get(url, headers=auth_header(token))
    print("USER STATS:", res.status_code, res.json())


# ---------------------------------------------------------
# 12. GET PROJECTS
# ---------------------------------------------------------
def get_projects_stats(token):
    url = f"{BASE_URL}/api/projects/open/"
    res = requests.get(url, headers=auth_header(token))
    print("GET PROJECTS STATS:", res.status_code, res.json())

# ---------------------------------------------------------
# RUN THE FULL WORKFLOW
# ---------------------------------------------------------
if __name__ == "__main__":
    print("\n==========================")
    print("STARTING FULL API TEST RUN")
    print("==========================\n")

    # USER 1 
    username1, email1, password1 = generate_user()
    register_user(username1, email1, password1)
    token1 = login(username1, password1)

    add_skill(token1, "Python")
    get_skills(token1)

    project_id = create_project(token1)
    list_open_projects(token1)

    # USER 2 
    username2, email2, password2 = generate_user()
    register_user(username2, email2, password2)
    token2 = login(username2, password2)

    express_interest(token2, project_id)

    accept_interest(token1, project_id, username2)

    complete_project(token1, project_id)
    get_user_stats(token1)

    delete_project(token1, project_id)

    get_projects_stats(token1)

    print("\n==========================")
    print("API TEST RUN COMPLETE")
    print("==========================\n")
