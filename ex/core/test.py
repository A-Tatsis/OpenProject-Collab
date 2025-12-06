from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import User, Skill, Project, CollaborationRequest


class APITests(APITestCase):

    def setUp(self):
        # Create user 1
        self.user1 = User.objects.create_user(
            username="alex",
            password="Pass1234!",
            email="alex@example.com"
        )

        # Create user 2
        self.user2 = User.objects.create_user(
            username="john",
            password="Pass1234!",
            email="john@example.com"
        )

        # Login user1
        response = self.client.post(reverse("token_obtain_pair"), {
            "username": "alex",
            "password": "Pass1234!"
        })

        self.assertEqual(response.status_code, 200)

        self.token1 = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token1)

    # -------------------
    # AUTHENTICATION TESTS
    # -------------------
    def test_register(self):
        response = self.client.post("/api/users/register/", {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "age": 22,
            "country": "USA",
            "residence": "New York",
            "username": "newuser",
            "password": "Pass1234!",
            "email": "new@example.com"
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_change_password(self):
        response = self.client.post("/api/users/change-password/", {
            "old_password": "Pass1234!",
            "new_password": "NewPass5678!"
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # -------------------
    # SKILL TESTS
    # -------------------
    def test_add_skill(self):
        response = self.client.post("/api/users/skills/add/", {"name": "Python"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_remove_skill(self):
        skill = Skill.objects.create(name="Django")
        self.user1.skills.add(skill)

        response = self.client.post("/api/users/skills/remove/", {"name": "Django"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # -------------------
    # PROJECT TESTS
    # -------------------
    def test_create_project(self):
        response = self.client.post("/api/projects/create/", {
            "project_name": "AI Platform",
            "description": "Test project",
            "maximum_collaborators": 3
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_open_projects_list(self):
        Project.objects.create(
            creator=self.user1,
            project_name="OpenProj",
            description="desc",
            maximum_collaborators=3
        )
        response = self.client.get("/api/projects/open/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # -------------------
    # COLLABORATION TESTS
    # -------------------
    def test_express_interest(self):
        project = Project.objects.create(
            creator=self.user1,
            project_name="TestProj",
            description="desc",
            maximum_collaborators=3
        )

        self.client.force_authenticate(user=self.user2)

        response = self.client.post(f"/api/projects/{project.id}/interest/", {
            "message": "I want to join"
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_accept_interest(self):
        project = Project.objects.create(
            creator=self.user1,
            project_name="Proj",
            description="desc",
            maximum_collaborators=3
        )

        CollaborationRequest.objects.create(project=project, user=self.user2)

        response = self.client.post(
            f"/api/projects/{project.id}/interest/{self.user2.username}/accept/"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_decline_interest(self):
        project = Project.objects.create(
            creator=self.user1,
            project_name="Proj2",
            description="desc",
            maximum_collaborators=3
        )

        CollaborationRequest.objects.create(project=project, user=self.user2)

        response = self.client.post(
            f"/api/projects/{project.id}/interest/{self.user2.username}/decline/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # -------------------
    # COMPLETE / DELETE PROJECT
    # -------------------
    def test_complete_project(self):
        project = Project.objects.create(
            creator=self.user1,
            project_name="CompletedProj",
            description="desc",
            maximum_collaborators=3
        )

        response = self.client.post(f"/api/projects/{project.id}/complete/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_delete_project(self):
        project = Project.objects.create(
            creator=self.user1,
            project_name="DeleteProj",
            description="desc",
            maximum_collaborators=3
        )

        response = self.client.delete(f"/api/projects/{project.id}/delete/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    # -------------------
    # USER STATS
    # -------------------
    def test_user_stats(self):
        Project.objects.create(
            creator=self.user1,
            project_name="S1",
            description="d",
            maximum_collaborators=3
        )

        response = self.client.get("/api/users/stats/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
