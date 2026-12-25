from datetime import date

from django.db.models import Count, Prefetch, ProtectedError, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Ascent, AscentParticipant, Climber, Club, Mountain, Route, Section
from .serializers import (AscentCompleteSerializer, AscentDetailSerializer, AscentSerializer,
                          ClimberDetailSerializer, ClimberSerializer, ClubDetailSerializer, ClubSerializer,
                          MountainDetailSerializer, MountainSerializer, ParticipantSerializer,
                          RouteDetailSerializer, RouteSerializer, SectionSerializer)


class DetailSerializerMixin:
    # GET одного объекта отдаёт вложенные связи, PUT/PATCH принимают плоские id
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return self.detail_serializer_class
        return self.serializer_class

    def perform_destroy(self, instance):
        # Клуб с альпинистами и маршрут с восхождениями защищены on_delete=PROTECT
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detail': 'Нельзя удалить: на объект ссылаются другие записи'})


# --- CRUD -----------------------------------------------------------------

class ClubListCreateView(generics.ListCreateAPIView):
    queryset = Club.objects.all()
    serializer_class = ClubSerializer


class ClubDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Club.objects.prefetch_related('climbers')
    serializer_class = ClubSerializer
    detail_serializer_class = ClubDetailSerializer


class ClimberListCreateView(generics.ListCreateAPIView):
    queryset = Climber.objects.all()
    serializer_class = ClimberSerializer


class ClimberDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Climber.objects.select_related('club')
    serializer_class = ClimberSerializer
    detail_serializer_class = ClimberDetailSerializer


class MountainListCreateView(generics.ListCreateAPIView):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer


class MountainDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Mountain.objects.prefetch_related('routes')
    serializer_class = MountainSerializer
    detail_serializer_class = MountainDetailSerializer


class RouteListCreateView(generics.ListCreateAPIView):
    queryset = Route.objects.all()
    serializer_class = RouteSerializer


class RouteDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Route.objects.select_related('mountain')
    serializer_class = RouteSerializer
    detail_serializer_class = RouteDetailSerializer


class SectionListCreateView(generics.ListCreateAPIView):
    queryset = Section.objects.annotate(ascents_count=Count('ascents')).prefetch_related('climbers')
    serializer_class = SectionSerializer


class SectionDetailView(generics.RetrieveUpdateAPIView):
    queryset = Section.objects.annotate(ascents_count=Count('ascents')).prefetch_related('climbers')
    serializer_class = SectionSerializer


class AscentListCreateView(generics.ListCreateAPIView):
    queryset = Ascent.objects.select_related('section').prefetch_related('climbers')
    serializer_class = AscentSerializer


class AscentDetailView(DetailSerializerMixin, generics.RetrieveUpdateDestroyAPIView):
    queryset = Ascent.objects.select_related('route__mountain', 'section').prefetch_related('participants__climber')
    serializer_class = AscentSerializer
    detail_serializer_class = AscentDetailSerializer


class ParticipantListCreateView(generics.ListCreateAPIView):
    queryset = AscentParticipant.objects.all()
    serializer_class = ParticipantSerializer


class ParticipantDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AscentParticipant.objects.all()
    serializer_class = ParticipantSerializer


class AscentCompleteView(APIView):
    """Внести итоги завершённого восхождения: фактические даты, успех группы и каждого участника."""

    def post(self, request, pk):
        ascent = get_object_or_404(Ascent, pk=pk)
        serializer = AscentCompleteSerializer(ascent, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(AscentDetailSerializer(ascent).data)


# --- Аналитика ------------------------------------------------------------

def get_period(request):
    # Период из параметров ?from=ГГГГ-ММ-ДД&to=ГГГГ-ММ-ДД
    try:
        start = date.fromisoformat(request.query_params['from'])
        end = date.fromisoformat(request.query_params['to'])
    except (KeyError, ValueError):
        raise ValidationError({'detail': 'Укажите период: ?from=ГГГГ-ММ-ДД&to=ГГГГ-ММ-ДД'})
    if end < start:
        raise ValidationError({'detail': 'Конец периода раньше начала'})
    return start, end


def ascents_in_period(start, end):
    # Восхождение попадает в период, если его фактические даты пересекаются с периодом
    return Ascent.objects.filter(actual_start__date__lte=end, actual_end__date__gte=start)


class ClimbersInPeriodView(APIView):
    """1. Альпинисты, совершавшие восхождения в указанный интервал дат."""

    def get(self, request):
        start, end = get_period(request)
        climbers = Climber.objects.filter(ascents__in=ascents_in_period(start, end)).distinct()
        return Response(ClimberSerializer(climbers, many=True).data)


class AscentsInPeriodView(APIView):
    """2. Восхождения (группы), которые проходили в указанный период."""

    def get(self, request):
        start, end = get_period(request)
        ascents = (ascents_in_period(start, end).select_related('route__mountain', 'section')
                   .prefetch_related('participants__climber').order_by('actual_start'))
        return Response(AscentDetailSerializer(ascents, many=True).data)


class ClimbersPerMountainView(APIView):
    """3. Сколько альпинистов побывало на каждой горе."""

    def get(self, request):
        mountains = Mountain.objects.annotate(
            climbers_count=Count(
                'routes__ascents__participants__climber', distinct=True,
                # «побывал» - участник фактически состоявшегося восхождения, дошедший до вершины
                filter=Q(routes__ascents__participants__outcome='success'),
            )
        ).order_by('-climbers_count', 'name')
        return Response([
            {'id': m.id, 'mountain': m.name, 'height': m.height, 'climbers_count': m.climbers_count}
            for m in mountains
        ])


class MountainsWithoutAscentsView(APIView):
    """4. Вершины, на которые не было восхождений."""

    def get(self, request):
        # Плановые, но не начавшиеся восхождения не считаются
        mountains = Mountain.objects.annotate(
            ascents_count=Count('routes__ascents', filter=Q(routes__ascents__actual_start__isnull=False))
        ).filter(ascents_count=0)
        return Response(MountainSerializer(mountains, many=True).data)


class ClimberMountainAscentsView(APIView):
    """5. Количество восхождений каждого альпиниста на каждую гору."""

    def get(self, request):
        rows = (AscentParticipant.objects.filter(ascent__actual_start__isnull=False)
                .values('climber_id', 'climber__last_name', 'climber__first_name',
                        'ascent__route__mountain_id', 'ascent__route__mountain__name')
                .annotate(ascents_count=Count('ascent', distinct=True))
                .order_by('climber__last_name', 'ascent__route__mountain__name'))
        return Response([
            {
                'climber_id': row['climber_id'],
                'climber': f"{row['climber__last_name']} {row['climber__first_name']}",
                'mountain_id': row['ascent__route__mountain_id'],
                'mountain': row['ascent__route__mountain__name'],
                'ascents_count': row['ascents_count'],
            }
            for row in rows
        ])


class MountainReportView(APIView):
    """Отчёт: для каждой горы - группы, восходившие в период, в хронологическом порядке."""

    def get(self, request):
        start, end = get_period(request)
        ascents = (ascents_in_period(start, end).select_related('route', 'section')
                   .annotate(members_count=Count('participants')).order_by('actual_start'))
        mountains = Mountain.objects.filter(routes__ascents__in=ascents).distinct().prefetch_related(
            Prefetch('routes__ascents', queryset=ascents, to_attr='period_ascents'))

        # Даты в том же формате и часовом поясе, что и в остальных ответах API
        as_text = serializers.DateTimeField().to_representation
        report = []
        total = 0
        for mountain in mountains:
            groups = sorted(
                (a for route in mountain.routes.all() for a in route.period_ascents),
                key=lambda a: a.actual_start,
            )
            report.append({
                'mountain': mountain.name,
                'height': mountain.height,
                'ascents': [
                    {
                        'id': a.id,
                        'title': a.title,
                        'section_name': a.section.name,
                        'route': a.route.name,
                        'actual_start': as_text(a.actual_start),
                        'actual_end': as_text(a.actual_end),
                        'is_successful': a.is_successful,
                        'members_count': a.members_count,
                    }
                    for a in groups
                ],
            })
            total += sum(a.members_count for a in groups)

        return Response({'from': start, 'to': end, 'mountains': report, 'total_participants': total})
