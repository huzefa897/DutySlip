from api.common.testing import Base
from api.models import Guest


class DutySlipInputTests(Base):
    def test_an_outstation_slip_saves_with_blank_times(self):
        slip = self.make_duty_slip(duty_type="outstation", start_time="", end_time="")
        self.assertIsNone(slip.start_time)

    def test_a_regular_slip_still_needs_its_times(self):
        res = self.client.post(
            "/api/duty-slips/", self.payload(start_time=""), format="json"
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("start_time", res.data)

    def test_changing_to_outstation_takes_the_current_rate(self):
        slip = self.make_duty_slip()
        self.client.put(
            f"/api/duty-slips/{slip.id}/",
            self.payload(duty_type="outstation"),
            format="json",
        )
        slip.refresh_from_db()
        self.assertEqual(slip.outstation_rate, 5)

    def test_another_companys_guest_is_refused(self):
        stranger = Guest.objects.create(company=self.other, name="Stranger")
        for url, body in (
            ("/api/duty-slips/", self.payload(guest=stranger.id)),
            ("/api/invoices/", {"company": self.company.id, "guest": stranger.id}),
        ):
            res = self.client.post(url, body, format="json")
            self.assertEqual(res.status_code, 400, url)
            self.assertIn("guest", res.data)
