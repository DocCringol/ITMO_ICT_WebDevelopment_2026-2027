from django.contrib import admin

from .models import Ascent, AscentParticipant, Climber, Club, Mountain, Route


class AscentParticipantInline(admin.TabularInline):
    model = AscentParticipant
    extra = 1


@admin.register(Ascent)
class AscentAdmin(admin.ModelAdmin):
    list_display = ('title', 'route', 'planned_start', 'actual_start', 'is_successful')
    list_filter = ('is_successful', 'route__mountain')
    inlines = [AscentParticipantInline]


admin.site.register(Club)
admin.site.register(Climber)
admin.site.register(Mountain)
admin.site.register(Route)
