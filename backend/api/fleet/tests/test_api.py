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
            },
        )
        self.assertEqual(len(self.client.get("/api/cars/").data), 1)
        self.make_trip()
        self.assertEqual(self.client.delete(url).status_code, 400)
