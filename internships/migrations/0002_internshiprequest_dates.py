# Lab 06: add start_date / end_date.
# Rows created in Lab 05 had no dates, so they get one-off placeholder values here.
import datetime

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('internships', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='internshiprequest',
            name='start_date',
            field=models.DateField(default=datetime.date(2027, 6, 1)),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='internshiprequest',
            name='end_date',
            field=models.DateField(default=datetime.date(2027, 9, 30)),
            preserve_default=False,
        ),
    ]
