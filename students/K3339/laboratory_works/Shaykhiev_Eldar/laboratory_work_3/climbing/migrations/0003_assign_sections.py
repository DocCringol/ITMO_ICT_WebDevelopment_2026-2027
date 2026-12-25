from django.db import migrations


def assign_sections(apps, schema_editor):
    Ascent = apps.get_model('climbing', 'Ascent')
    Participant = apps.get_model('climbing', 'AscentParticipant')
    Section = apps.get_model('climbing', 'Section')
    database = schema_editor.connection.alias

    # У прежних записей не было общего идентификатора отделения.
    for ascent in Ascent.objects.using(database).filter(section__isnull=True).iterator():
        participants = list(Participant.objects.using(database).filter(ascent_id=ascent.pk)
                            .order_by('pk').values_list('climber_id', 'is_leader'))
        leader = next((climber_id for climber_id, is_leader in participants if is_leader), None)
        section = Section.objects.using(database).create(name=ascent.title, leader_id=leader)
        section.climbers.set([climber_id for climber_id, _ in participants])
        ascent.section_id = section.pk
        ascent.save(using=database, update_fields=['section'])


class Migration(migrations.Migration):
    dependencies = [('climbing', '0002_sections')]
    operations = [migrations.RunPython(assign_sections, migrations.RunPython.noop)]
