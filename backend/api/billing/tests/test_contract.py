from api.common.testing import Base


class CompanyRateContractTests(Base):
    def test_create_update_list_and_delete(self):
        url = f"/api/companies/{self.company.id}/rates/"
        data = {"car": self.car.id, "base_rate": 85, "extra_km_rate": ""}
        created = self.client.post(url, data, format="json")
        self.assertEqual(created.status_code, 201)
        updated = self.client.post(url, data, format="json")
        self.assertEqual(updated.status_code, 200)
        (rate,) = self.client.get(url).data
        self.assertEqual(
            rate,
            {
                "id": rate["id"],
                "company": self.company.id,
                "car": self.car.id,
                "car_name": "Car",
                "company_name": "A",
                "base_rate": "85.00",
                "extra_km_rate": None,
                "extra_hr_rate": None,
                "outstation_rate": None,
            },
        )
        self.assertEqual(self.client.delete(f"{url}{self.car.id}/").status_code, 204)
        self.assertEqual(self.client.get(url).data, [])
