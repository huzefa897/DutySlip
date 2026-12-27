from django.db import migrations

DETAILS = ("name", "abn", "address", "phone", "email", "logo", "currency")


def fill_from_current_records(apps, schema_editor):
    """Earlier details weren't kept, so existing records take today's."""
    model = apps.get_model
    settings = model("api", "BusinessSettings").objects.first()
    business = None
    if settings:
        business = model("api", "BusinessSnapshot").objects.create(
            **{name: getattr(settings, name) for name in DETAILS}
        )
    for company in model("api", "Company").objects.all():
        model("api", "Invoice").objects.filter(company=company).update(
            company_name=company.name, company_abn=company.abn
        )
        model("api", "DutySlip").objects.filter(company=company).update(
            company_name=company.name
        )
    for car in model("api", "Car").objects.all():
        model("api", "DutySlip").objects.filter(car=car).update(car_name=car.name)
    model("api", "Invoice").objects.update(business=business)
    model("api", "DutySlip").objects.update(business=business)


class Migration(migrations.Migration):
    dependencies = [("api", "0018_snapshots")]

    operations = [
        migrations.RunPython(fill_from_current_records, migrations.RunPython.noop),
    ]
