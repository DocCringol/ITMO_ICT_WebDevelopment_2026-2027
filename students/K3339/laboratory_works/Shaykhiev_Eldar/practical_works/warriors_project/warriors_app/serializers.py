from rest_framework import serializers

from .models import Profession, Skill, Warrior


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'title']


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = ['id', 'title', 'description']


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = '__all__'


class WarriorProfessionSerializer(serializers.ModelSerializer):
    # Профессия вложенным объектом, а не id
    profession = ProfessionSerializer()
    race = serializers.CharField(source='get_race_display', read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'profession']


class WarriorSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(many=True)
    race = serializers.CharField(source='get_race_display', read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'skill']


class WarriorNestedSerializer(serializers.ModelSerializer):
    profession = ProfessionSerializer()
    skill = SkillSerializer(many=True)
    race = serializers.CharField(source='get_race_display', read_only=True)

    class Meta:
        model = Warrior
        fields = ['id', 'name', 'race', 'level', 'profession', 'skill']


class WarriorUpdateSerializer(serializers.ModelSerializer):
    # Для редактирования профессия передаётся id, умения меняются через SkillOfWarrior
    class Meta:
        model = Warrior
        fields = ['name', 'race', 'level', 'profession']
