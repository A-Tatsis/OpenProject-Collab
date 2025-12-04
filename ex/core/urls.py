from django.urls import path
from .views import (
    RegisterView,
    GetSkillView,
    AddSkillView,
    RemoveSkillView,
    ChangePasswordView,
    ProjectCreateView,
    OpenProjectsListView,
    ExpressInterestView,
    AcceptInterestView,
    DeclineInterestView,
    CompleteProjectView,
    DeleteProjectView,
    UserStatsView,
)

urlpatterns = [
    # User
    path("users/register/", RegisterView.as_view(), name="register"),
    path("users/skills/", GetSkillView.as_view(), name="get-skill"),
    path("users/skills/add/", AddSkillView.as_view(), name="add-skill"),
    path("users/skills/remove/", RemoveSkillView.as_view(), name="remove-skill"),
    path("users/change-password/", ChangePasswordView.as_view(), name="change-password"),

    # Projects
    path("projects/create/", ProjectCreateView.as_view(), name="project-create"),
    path("projects/open/", OpenProjectsListView.as_view(), name="projects-open"),
    path("projects/<int:project_id>/interest/", ExpressInterestView.as_view(), name="express-interest"),
    path("projects/<int:project_id>/interest/<str:username>/accept/", AcceptInterestView.as_view(), name="accept-interest"),
    path("projects/<int:project_id>/interest/<str:username>/decline/", DeclineInterestView.as_view(), name="decline-interest"),
    path("projects/<int:project_id>/complete/", CompleteProjectView.as_view(), name="complete-project"),
    path("projects/<int:project_id>/delete/", DeleteProjectView.as_view(), name="delete-project"),

    # User stats
    path("users/stats/", UserStatsView.as_view(), name="user-stats"),
]
