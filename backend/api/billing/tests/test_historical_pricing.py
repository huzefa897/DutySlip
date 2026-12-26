"""A priced duty slip keeps its rates when standard or company rates change."""

from api.common.testing import Base
from api.common.testing_documents import cell_texts, pdf_html, table_rows, workbook
from api.models import Car, CompanyCarRate, DutySlip, Invoice


class HistoricalPricingTests(Base):
    def setUp(self):
        super().setUp()
        self.company_rate = CompanyCarRate.objects.create(
            company=self.company, car=self.car, base_rate=90
        )
        self.invoice = Invoice.objects.create(company=self.company)

    def change_every_rate(self):
        Car.objects.filter(pk=self.car.pk).update(
            base_rate=500, extra_km_rate=50, extra_hr_rate=60, outstation_rate=70
        )
        CompanyCarRate.objects.filter(pk=self.company_rate.pk).update(base_rate=400)

    def excel_row(self):
        response = self.client.get(f"/api/invoices/{self.invoice.id}/excel/")
        sheet = workbook(response).active
        (row,) = table_rows(sheet)
        return row, cell_texts(sheet)

    def test_total_excel_and_pdf_keep_the_original_values(self):
        duty_slip = self.make_trip(invoice=self.invoice.id)  # 90 + 20 km x 2
        self.change_every_rate()
        self.client.put(
            f"/api/trips/{duty_slip.id}/",
            self.payload(invoice=self.invoice.id, notes="edited"),
            format="json",
        )

        duty_slip.refresh_from_db()
        self.invoice.refresh_from_db()
        self.assertEqual(duty_slip.row_total, 130)
        self.assertEqual(self.invoice.grand_total, 130)

        row, texts = self.excel_row()
        self.assertEqual(row["Basic Rate"], 90)
        self.assertEqual(row["Extra KMs Amt"], 40)
        self.assertEqual(row["Total Amount"], 130)
        self.assertIn("Grand Total: $130.00", texts)

        html = pdf_html(self.client, f"/api/invoices/{self.invoice.id}/pdf/")
        self.assertEqual(html.count("$130.00"), 2)  # the row and the total

    def test_an_outstation_slip_keeps_its_rate_and_total(self):
        Invoice.objects.filter(pk=self.invoice.pk).update(invoice_type="outstation")
        duty_slip = self.make_trip(trip_type="outstation", invoice=self.invoice.id)
        self.change_every_rate()
        self.client.put(
            f"/api/trips/{duty_slip.id}/",
            self.payload(trip_type="outstation", invoice=self.invoice.id),
            format="json",
        )
        duty_slip.refresh_from_db()
        self.assertEqual(duty_slip.outstation_rate, 5)
        self.assertEqual(duty_slip.row_total, 500)

    # The next two record current behaviour that is listed as a defect in
    # Package-layout.md. A move must not change it; a fix should change them.

    def test_current_behaviour_outstation_excel_shows_todays_base_rate(self):
        Invoice.objects.filter(pk=self.invoice.pk).update(invoice_type="outstation")
        self.make_trip(trip_type="outstation", invoice=self.invoice.id)
        self.assertEqual(self.excel_row()[0]["Basic Rate"], 90)
        self.change_every_rate()
        self.assertEqual(self.excel_row()[0]["Basic Rate"], 400)

    def test_current_behaviour_excel_falls_back_to_the_standard_base_rate(self):
        self.company_rate.delete()
        Invoice.objects.filter(pk=self.invoice.pk).update(invoice_type="outstation")
        self.make_trip(trip_type="outstation", invoice=self.invoice.id)
        self.assertEqual(self.excel_row()[0]["Basic Rate"], 100)

    def test_current_behaviour_a_zero_outstation_rate_is_priced_again(self):
        Car.objects.filter(pk=self.car.pk).update(outstation_rate=0)
        duty_slip = self.make_trip(trip_type="outstation")
        Car.objects.filter(pk=self.car.pk).update(outstation_rate=7)
        self.client.put(
            f"/api/trips/{duty_slip.id}/",
            self.payload(trip_type="outstation"),
            format="json",
        )
        self.assertEqual(DutySlip.objects.get().row_total, 700)
