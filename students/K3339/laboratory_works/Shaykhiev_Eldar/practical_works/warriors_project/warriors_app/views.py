from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Skill, Warrior
from .serializers import (SkillSerializer, WarriorNestedSerializer, WarriorProfessionSerializer,
                          WarriorSkillSerializer, WarriorUpdateSerializer)


class SkillAPIView(APIView):
    def get(self, request):
        skills = Skill.objects.all()
        serializer = SkillSerializer(skills, many=True)
        return Response({'Skills': serializer.data})

    def post(self, request):
        skill = request.data.get('skill')
        serializer = SkillSerializer(data=skill)
        serializer.is_valid(raise_exception=True)
        skill_saved = serializer.save()
        return Response({'Success': f"Skill '{skill_saved.title}' created successfully."}, status=status.HTTP_201_CREATED)


class WarriorProfessionListAPIView(generics.ListAPIView):
    serializer_class = WarriorProfessionSerializer
    # select_related: профессии подтягиваются тем же SQL-запросом
    queryset = Warrior.objects.select_related('profession')


class WarriorSkillListAPIView(generics.ListAPIView):
    serializer_class = WarriorSkillSerializer
    queryset = Warrior.objects.prefetch_related('skill')


class WarriorDetailAPIView(generics.RetrieveAPIView):
    serializer_class = WarriorNestedSerializer
    queryset = Warrior.objects.select_related('profession').prefetch_related('skill')


class WarriorDeleteAPIView(generics.DestroyAPIView):
    queryset = Warrior.objects.all()


class WarriorUpdateAPIView(generics.UpdateAPIView):
    serializer_class = WarriorUpdateSerializer
    queryset = Warrior.objects.all()
