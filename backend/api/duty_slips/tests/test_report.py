from api.common.testing import Base
from api.common.testing_documents import cell_texts, table_rows, workbook


class DutySlipExcelTests(Base):
    def test_report_values(self):
        self.make_trip(driver_bhatta=10)
        self.make_trip(date="2025-07-01", parking=5)
        response = self.client.get("/api/trips/excel/?date_to=2025-06-30")
        sheet = workbook(response).active
        (row,) = table_rows(sheet)
        self.assertEqual(
            row,
            {
                "Date": "01/06/2025",
                "Trip Type": "Regular Trip",
                "Party": "Guest",
                "Company": "A",
                "Car": "Car",
                "Total KMs": 100,
                "Extra Hrs": 0,
                "Bhatta": 10,
                "Parking": 0,
                "Invoice": "Unassigned",
                "Row Total": 150,
            },
        )
        self.assertIn("Grand Total: $150.00", cell_texts(sheet))
