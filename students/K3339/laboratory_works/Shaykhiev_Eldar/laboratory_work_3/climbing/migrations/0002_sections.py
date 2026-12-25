import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('climbing', '0001_initial')]

    operations = [
        migrations.CreateModel(
            name='Section',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200, verbose_name='Название отделения')),
                ('climbers', models.ManyToManyField(related_name='sections', to='climbing.climber', verbose_name='Состав')),
                ('leader', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT,
                                             related_name='led_sections', to='climbing.climber', verbose_name='Руководитель')),
            ],
            options={
                'verbose_name': 'Отделение',
                'verbose_name_plural': 'Отделения',
                'ordering': ['name', 'pk'],
            },
        ),
        migrations.AddField(
            model_name='ascent',
            name='section',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT,
                                    related_name='ascents', to='climbing.section', verbose_name='Отделение'),
        ),
        migrations.AlterField(
            model_name='ascent', name='title',
            field=models.CharField(max_length=200, verbose_name='Название восхождения'),
        ),
        migrations.AlterField(
            model_name='ascent', name='is_successful',
            field=models.BooleanField(blank=True, null=True, verbose_name='Успешно для отделения'),
        ),
        migrations.AlterField(
            model_name='ascent', name='report',
            field=models.TextField(blank=True, verbose_name='Пояснение об отделении'),
        ),
        migrations.AlterField(
            model_name='ascentparticipant', name='is_leader',
            field=models.BooleanField(default=False, verbose_name='Руководитель на восхождении'),
        ),
    ]
