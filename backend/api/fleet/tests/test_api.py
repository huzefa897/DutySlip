from api.common.testing import Base


class CarContractTests(Base):
    def test_car_fields_and_referenced_car_is_kept(self):
        url = f"/api/cars/{self.car.id}/"
        self.assertEqual(
            self.client.get(url).data,
            {
                "id": self.car.id,
                "name": "Car",
                "base_rate": "100.00",
                "extra_km_rate": "2.00",
                "extra_hr_rate": "3.00",
                "outstation_rate": "5.00",
                "model_url": "",
            },
        )
        self.assertEqual(len(self.client.get("/api/cars/").data), 1)
        self.make_duty_slip()
        self.assertEqual(self.client.delete(url).status_code, 400)

    def test_create_update_invalid_and_missing(self):
        url = "/api/cars/"
        created = self.client.post(
            url,
            {"name": "Van", "base_rate": 1, "extra_km_rate": 1, "extra_hr_rate": 1},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        detail = f"{url}{created.data['id']}/"
        changed = self.client.put(
            detail,
            {
                "base_rate": 1,
                "extra_km_rate": 1,
                "extra_hr_rate": 1,
                "name": "Z",
            },
            format="json",
        )
        self.assertEqual((changed.status_code, changed.data["name"]), (200, "Z"))
        self.assertIn("name", self.client.post(url, {}, format="json").data)
        self.assertEqual(self.client.put(detail, {}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        missing = self.client.get(detail)
        self.assertEqual(
            (missing.status_code, missing.data["error"]), (404, "Car not found")
        )
