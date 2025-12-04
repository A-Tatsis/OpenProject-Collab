from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import User, Skill, Project, CollaborationRequest
from .serializers import (UserSerializer, SkillSerializer, ProjectSerializer, ProjectCreateSerializer,
CollaborationRequestSerializer, ApplicantSerializer, UserPublicSerializer,
PasswordChangeSerializer)
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from django.db import models


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class GetSkillView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({'skills':SkillSerializer(request.user.skills.all(), many=True).data}, status=200)


class AddSkillView(APIView):
    permission_classes = [permissions.IsAuthenticated]


    def post(self, request):
        name = request.data.get('name')
        if not name:
            return Response({'detail':'Skill name required'}, status=400)
        if request.user.skills.count() >= 3:
            return Response({'detail':'At most 3 skills allowed'}, status=400)
        skill, _ = Skill.objects.get_or_create(name=name)
        request.user.skills.add(skill)
        return Response(SkillSerializer(skill).data, status=201)


class RemoveSkillView(APIView):
    permission_classes = [permissions.IsAuthenticated]


    def post(self, request):
        name = request.data.get('name')
        if not name:
            return Response({'detail':'Skill name required'}, status=400)
        try:
            skill = Skill.objects.get(name=name)
        except Skill.DoesNotExist:
            return Response({'detail':'Skill not found'}, status=404)
        request.user.skills.remove(skill)
        return Response({'detail':'removed'})


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]


    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']

        if not request.user.check_password(old_password):
            return Response({'detail': 'Old password is incorrect.'}, status=400)
        
        request.user.set_password(new_password)
        request.user.save()

        return Response({'detail': 'Password changed successfully.'}, status=200)



class ProjectCreateView(generics.CreateAPIView):
    serializer_class = ProjectCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)


class OpenProjectsListView(generics.ListAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only return projects that are not completed and still have space
        return (
            Project.objects.filter(is_completed=False)
            .annotate(collaborator_count=models.Count("collaborators"))
            .filter(collaborator_count__lt=models.F("maximum_collaborators"))
        )


class ExpressInterestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, project_id):
        project = get_object_or_404(Project, pk=project_id)

        if project.creator == request.user:
            return Response({"detail": "You cannot apply to your own project."}, status=400)

        # Check if already applied
        if CollaborationRequest.objects.filter(project=project, user=request.user).exists():
            return Response({"detail": "Already applied to this project."}, status=400)

        CollaborationRequest.objects.create(
            project=project,
            user=request.user,
            message=request.data.get("message", "")
        )

        return Response({"detail": "Interest expressed successfully."}, status=201)


class AcceptInterestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, project_id, username):
        project = get_object_or_404(Project, pk=project_id)

        if project.creator != request.user:
            return Response({"detail": "Not allowed."}, status=403)

        applicant = get_object_or_404(User, username=username)

        try:
            req = CollaborationRequest.objects.get(project=project, user=applicant)
        except CollaborationRequest.DoesNotExist:
            return Response({"detail": "No request from this user."}, status=404)

        if project.collaborators.count() >= project.maximum_collaborators:
            return Response({"detail": "Project is full."}, status=400)

        project.collaborators.add(applicant)
        req.status = "accepted"
        req.save()

        return Response({"detail": "Collaborator added."})


class DeclineInterestView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, project_id, username):
        project = get_object_or_404(Project, pk=project_id)

        if project.creator != request.user:
            return Response({"detail": "Not allowed."}, status=403)

        applicant = get_object_or_404(User, username=username)

        try:
            req = CollaborationRequest.objects.get(project=project, user=applicant)
        except CollaborationRequest.DoesNotExist:
            return Response({"detail": "No request from this user."}, status=404)

        req.status = "declined"
        req.save()

        return Response({"detail": "Request declined."})


class CompleteProjectView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, project_id):
        project = get_object_or_404(Project, pk=project_id)

        if project.creator != request.user:
            return Response({"detail": "Not allowed."}, status=403)

        project.is_completed = True
        project.save()

        return Response({"detail": "Project marked as completed."})


class DeleteProjectView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, project_id):
        project = get_object_or_404(Project, pk=project_id)

        if project.creator != request.user:
            return Response({"detail": "Not allowed."}, status=403)

        project.delete()
        return Response({"detail": "Project deleted."}, status=204)


class UserStatsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        created_count = request.user.projects_created.count()
        contributed_count = request.user.projects_contributed.count()

        return Response({
            "projects_created": created_count,
            "projects_contributed": contributed_count,
            "skills": SkillSerializer(request.user.skills.all(), many=True).data
        })
