from rest_framework import serializers
from .models import User, Skill, Project, CollaborationRequest
from django.contrib.auth.password_validation import validate_password


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name']


class UserPublicSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'skills']


class UserSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True, required=False)
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'password',
            'first_name',
            'last_name',
            'email',
            'age',
            'country',
            'residence',
            'skills'
        ]

    def create(self, validated_data):
        skills_data = validated_data.pop('skills', [])
        password = validated_data.pop('password')

        user = User(**validated_data)
        user.set_password(password)
        user.save()

        for s in skills_data:
            skill_obj, _ = Skill.objects.get_or_create(name=s['name'])
            user.skills.add(skill_obj)

        return user


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )


class ProjectSerializer(serializers.ModelSerializer):
    creator = serializers.ReadOnlyField(source='creator.username')
    collaborators = serializers.SlugRelatedField(
        many=True,
        slug_field='username',
        read_only=True
    )

    class Meta:
        model = Project
        fields = [
            'id',
            'creator',
            'project_name',
            'description',
            'maximum_collaborators',
            'collaborators',
            'is_completed',
            'created_at'
        ]


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['project_name', 'description', 'maximum_collaborators']


class CollaborationRequestSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    project = serializers.ReadOnlyField(source='project.id')

    class Meta:
        model = CollaborationRequest
        fields = ['id', 'project', 'user', 'message', 'status', 'created_at']


class ApplicantSerializer(serializers.ModelSerializer):
    skills = SkillSerializer(many=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'skills']
