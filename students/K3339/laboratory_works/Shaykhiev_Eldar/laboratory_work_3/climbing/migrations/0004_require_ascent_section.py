import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('climbing', '0003_assign_sections')]

    operations = [
        migrations.AlterField(
            model_name='ascent',
            name='section',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='ascents',
                                    to='climbing.section', verbose_name='Отделение'),
        ),
    ]
