from api.common.testing import Base
from api.models import Company, CompanyRate


class PriceHistoryTests(Base):
    def car_data(self, **extra):
        return {
            "name": "Camry",
            "base_rate": "100.00",
            "extra_km_rate": "2.00",
            "extra_hr_rate": "12.00",
            "outstation_rate": "3.00",
            **extra,
        }

    def history(self):
        res = self.client.get(f"/api/cars/{self.car.id}/price-history/")
        self.assertEqual(res.status_code, 200)
        return res.data

    def put_car(self, **extra):
        res = self.client.put(
            f"/api/cars/{self.car.id}/", self.car_data(**extra), format="json"
        )
        self.assertEqual(res.status_code, 200, res.data)

    def save_rate(self, **rate):
        self.client.post(
            f"/api/companies/{self.company.id}/rates/",
            {"car": self.car.id, **rate},
            format="json",
        )

    def test_a_car_price_change_keeps_the_old_and_new_values(self):
        self.put_car()
        self.put_car(base_rate="150.00")

        latest = self.history()[0]
        self.assertEqual(latest["company_name"], None)
        self.assertEqual(latest["action"], "updated")
        self.assertEqual(latest["changes"], {"base_rate": ["100.00", "150.00"]})

    def test_saving_the_same_prices_adds_nothing(self):
        self.put_car()
        before = len(self.history())
        self.put_car()
        self.assertEqual(len(self.history()), before)

    def test_company_rates_are_included_newest_first(self):
        self.save_rate(base_rate="90")
        self.save_rate(base_rate="95")
        self.client.delete(f"/api/companies/{self.company.id}/rates/{self.car.id}/")

        removed, changed, added = self.history()[:3]
        self.assertEqual(added["company_name"], self.company.name)
        self.assertEqual(added["changes"], {"base_rate": [None, "90.00"]})
        self.assertEqual(changed["changes"], {"base_rate": ["90.00", "95.00"]})
        self.assertEqual(removed["action"], "deleted")
        self.assertEqual(removed["changes"], {"base_rate": ["95.00", None]})

    def test_a_car_lists_its_company_rates(self):
        other = Company.objects.create(name="Zed", abn="9")
        CompanyRate.objects.create(company=other, car=self.car, base_rate=80)
        self.save_rate(base_rate="90")

        res = self.client.get(f"/api/cars/{self.car.id}/rates/")

        self.assertEqual(
            [(r["company_name"], r["base_rate"]) for r in res.data],
            [(self.company.name, "90.00"), ("Zed", "80.00")],
        )

    def test_a_missing_car_is_not_found(self):
        for path in ("rates", "price-history"):
            self.assertEqual(self.client.get(f"/api/cars/999/{path}/").status_code, 404)
