from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from .utils import send_invitation_mail
from .tokens import createInvitation
User = get_user_model()
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(max_length=10, write_only=True)
    confirm_password = serializers.CharField(max_length=100, write_only=True)
    groups = serializers.SlugRelatedField(
    many=True,
    read_only=True,
    slug_field="name"
)
    class Meta:
        model = User
        fields = ['uid', 'lastname', 'firstname', 'email', 'role', 'password', 'confirm_password', 'groups']
        read_only_fields = ['uid']
        extra_kwargs = {
            'password': {'write_only':True}
        }

    def validate_role(self, value):
        if value not in ['student', 'teacher']:
            raise serializers.ValidationError("Unknown role")
        return value
    
    def validate(self, validated_data):
        if not validated_data['password']:
            raise serializers.ValidationError({"password": "Le mot de passe est attendu"})
        
        if not validated_data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Le mot de passe de confirmation est attendu"})

        if validated_data['password'] != validated_data['confirm_password']:
            raise serializers.ValidationError({"password": "Mot de passe non conforme"})
        
        return validated_data

    def create(self, validated_data):
        validated_data.pop("confirm_password")
    
        validated_data['is_active'] = False if validated_data['role'] == 'student' else True
        role = validated_data.pop('role')

        user = User.objects.create_user(**validated_data)
        if role == 'student':
            student_group = Group.objects.get(name="Student")
            user.groups.add(student_group)
            token = createInvitation(user=user)
            send_invitation_mail(user.email, token)
        else:
            teacher_group = Group.objects.get(name="Teacher")
            user.groups.add(teacher_group)
        return user
    



class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        data['user'] = {
            'uid': str(self.user.uid),
            'firstname': self.user.firstname,
            'lastname': self.user.lastname,
            'email': self.user.email,
            'groups': list(self.user.groups.values_list('name', flat=True))
        }

        return data
    

class me_serializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
    many=True,
    read_only=True,
    slug_field="name")

    class Meta :
        model = User
        fields = ['uid', 'lastname', 'firstname', 'email', 'groups']