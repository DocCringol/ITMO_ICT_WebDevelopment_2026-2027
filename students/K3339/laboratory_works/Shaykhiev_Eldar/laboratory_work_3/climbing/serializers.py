from django.db import transaction
from rest_framework import serializers

from .models import Ascent, AscentParticipant, Climber, Club, Mountain, Route, Section


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = '__all__'


class ClimberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Climber
        fields = '__all__'


class ClubDetailSerializer(serializers.ModelSerializer):
    # 1:М - клуб и вложенный список его альпинистов
    climbers = ClimberSerializer(many=True, read_only=True)

    class Meta:
        model = Club
        fields = '__all__'


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = '__all__'


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = '__all__'


class MountainDetailSerializer(serializers.ModelSerializer):
    routes = RouteSerializer(many=True, read_only=True)

    class Meta:
        model = Mountain
        fields = '__all__'


class RouteDetailSerializer(serializers.ModelSerializer):
    mountain = MountainSerializer(read_only=True)

    class Meta:
        model = Route
        fields = '__all__'


class SectionSerializer(serializers.ModelSerializer):
    climbers = serializers.PrimaryKeyRelatedField(queryset=Climber.objects.all(), many=True)
    leader = serializers.PrimaryKeyRelatedField(queryset=Climber.objects.all(), required=True)
    ascents_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Section
        fields = ['id', 'name', 'climbers', 'leader', 'ascents_count']

    @staticmethod
    def check_roster(climbers, leader):
        if not climbers:
            raise serializers.ValidationError({'climbers': 'Добавьте участников отделения'})
        if leader not in climbers:
            raise serializers.ValidationError({'leader': 'Руководитель должен входить в отделение'})

    @transaction.atomic
    def create(self, validated_data):
        self.check_roster(validated_data['climbers'], validated_data['leader'])
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        instance = Section.objects.select_for_update().get(pk=instance.pk)
        climbers = validated_data.get('climbers', instance.climbers.all())
        leader = validated_data.get('leader', instance.leader)
        self.check_roster(climbers, leader)
        return super().update(instance, validated_data)


class AscentSerializer(serializers.ModelSerializer):
    # Связь М:М идёт через AscentParticipant, поэтому DRF сам её не пишет -
    # состав группы передаётся списком id и сохраняется вручную
    climbers = serializers.PrimaryKeyRelatedField(many=True, queryset=Climber.objects.all(), required=False,
                                                  label='Участники')
    leader = serializers.PrimaryKeyRelatedField(queryset=Climber.objects.all(), required=False,
                                                write_only=True, label='Руководитель')
    section = serializers.PrimaryKeyRelatedField(queryset=Section.objects.all(), required=False)
    section_name = serializers.CharField(source='section.name', read_only=True)

    class Meta:
        model = Ascent
        fields = '__all__'

    def validate(self, data):
        planned_start = data.get('planned_start', getattr(self.instance, 'planned_start', None))
        planned_end = data.get('planned_end', getattr(self.instance, 'planned_end', None))
        if planned_start and planned_end and planned_end < planned_start:
            raise serializers.ValidationError('Плановое завершение раньше планового начала')
        actual_start = data.get('actual_start', getattr(self.instance, 'actual_start', None))
        actual_end = data.get('actual_end', getattr(self.instance, 'actual_end', None))
        if actual_start and actual_end and actual_end < actual_start:
            raise serializers.ValidationError('Фактическое завершение раньше фактического начала')
        section = data.get('section')
        if section and self.instance and section.pk != self.instance.section_id:
            raise serializers.ValidationError({'section': 'Отделение выбирается при создании восхождения'})
        if section and not self.instance and ('climbers' in data or 'leader' in data):
            raise serializers.ValidationError({'section': 'Состав и руководитель берутся из отделения'})
        if 'leader' in data:
            climbers = data.get('climbers')
            if climbers is None:
                climbers = self.instance.climbers.all() if self.instance else []
            if data['leader'] not in climbers:
                raise serializers.ValidationError({'leader': 'Руководитель должен входить в состав восхождения'})
        return data

    def create(self, validated_data):
        climbers = validated_data.pop('climbers', [])
        leader = validated_data.pop('leader', None)
        section = validated_data.pop('section', None)
        with transaction.atomic():
            if section:
                # Изменение состава отделения и создание восхождения используют одну блокировку.
                section = Section.objects.select_for_update().filter(pk=section.pk).first()
                if section is None:
                    raise serializers.ValidationError({'section': 'Отделение не найдено'})
                climbers = list(section.climbers.all())
                leader = section.leader
                if not climbers or leader not in climbers:
                    raise serializers.ValidationError({'section': 'Заполните состав и руководителя отделения'})
            else:
                # Запросы ЛР3 могут по-прежнему передавать состав напрямую.
                section = Section.objects.create(name=validated_data['title'], leader=leader)
                section.climbers.set(climbers)
            ascent = Ascent.objects.create(section=section, **validated_data)
            ascent.climbers.set(climbers)
            if leader:
                ascent.participants.filter(climber=leader).update(is_leader=True)
        return ascent

    def update(self, instance, validated_data):
        validated_data.pop('section', None)
        climbers = validated_data.pop('climbers', None)
        leader = validated_data.pop('leader', None)
        with transaction.atomic():
            instance = super().update(instance, validated_data)
            if climbers is not None:
                instance.climbers.set(climbers)
            if leader:
                instance.participants.filter(is_leader=True).exclude(climber=leader).update(is_leader=False)
                instance.participants.filter(climber=leader).update(is_leader=True)
        return instance


class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = AscentParticipant
        fields = '__all__'


class ParticipantNestedSerializer(serializers.ModelSerializer):
    climber = ClimberSerializer(read_only=True)
    outcome_display = serializers.CharField(source='get_outcome_display', read_only=True)

    class Meta:
        model = AscentParticipant
        fields = ['id', 'climber', 'outcome', 'outcome_display', 'incident', 'is_leader']


class AscentDetailSerializer(serializers.ModelSerializer):
    # М:М - восхождение с вложенными участниками (через ассоциативную модель) и маршрутом
    route = RouteDetailSerializer(read_only=True)
    participants = ParticipantNestedSerializer(many=True, read_only=True)
    section_name = serializers.CharField(source='section.name', read_only=True)

    class Meta:
        model = Ascent
        exclude = ['climbers']


class ClimberDetailSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    ascents = serializers.SerializerMethodField()

    class Meta:
        model = Climber
        fields = '__all__'

    def get_ascents(self, climber):
        as_text = serializers.DateTimeField().to_representation
        return [
            {
                'ascent': p.ascent_id,
                'title': p.ascent.title,
                'mountain': p.ascent.route.mountain.name,
                'planned_start': as_text(p.ascent.planned_start),
                'outcome': p.get_outcome_display(),
            }
            for p in climber.participations.select_related('ascent__route__mountain')
            .order_by('ascent__planned_start')
        ]


class ParticipantResultSerializer(serializers.Serializer):
    climber = serializers.PrimaryKeyRelatedField(queryset=Climber.objects.all())
    outcome = serializers.ChoiceField(choices=AscentParticipant.OUTCOMES)
    incident = serializers.CharField(required=False, allow_blank=True, default='')


class AscentCompleteSerializer(serializers.Serializer):
    # Фактические даты и итоги восхождения для отделения и каждого участника.
    actual_start = serializers.DateTimeField()
    actual_end = serializers.DateTimeField()
    is_successful = serializers.BooleanField()
    report = serializers.CharField(required=False, allow_blank=True, default='')
    participants = ParticipantResultSerializer(many=True)

    def validate(self, data):
        if data['actual_end'] < data['actual_start']:
            raise serializers.ValidationError('Фактическое завершение раньше фактического начала')
        climbers = set(self.instance.climbers.values_list('id', flat=True))
        sent = [p['climber'].id for p in data['participants']]
        if set(sent) != climbers or len(sent) != len(climbers):
            raise serializers.ValidationError('Нужно указать итог для каждого участника восхождения ровно один раз')
        return data

    def update(self, ascent, validated_data):
        participants = validated_data.pop('participants')
        with transaction.atomic():
            for field, value in validated_data.items():
                setattr(ascent, field, value)
            ascent.save()
            for item in participants:
                AscentParticipant.objects.filter(ascent=ascent, climber=item['climber']).update(
                    outcome=item['outcome'], incident=item['incident'])
        return ascent
