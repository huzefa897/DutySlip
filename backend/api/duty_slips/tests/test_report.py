from api.common.testing import Base
from api.common.testing_documents import cell_texts, table_rows, workbook


class DutySlipExcelTests(Base):
    def test_report_values(self):
        self.make_duty_slip(driver_bhatta=10)
        self.make_duty_slip(date="2025-07-01", parking=5)
        response = self.client.get("/api/duty-slips/excel/?date_to=2025-06-30")
        sheet = workbook(response).active
        (row,) = table_rows(sheet)
        self.assertEqual(
            row,
            {
                "Date": "01/06/2025",
                "Duty Type": "Regular",
                "Guest": "Guest",
                "Company": "A",
                "Car": "Car",
                "Total KMs": 100,
                "Extra Hrs": 0,
                "Driver Bhatta": 10,
                "Parking": 0,
                "Invoice": "Unassigned",
                "Amount": 150,
            },
        )
        self.assertIn("Total: $150.00", cell_texts(sheet))
