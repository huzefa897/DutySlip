from api.common.testing import Base

ID = "53e59ae1c5a2495bb80ef7da99e2595a"
SAVED = f"https://sketchfab.com/models/{ID}"


class ModelLinkTests(Base):
    def put(self, **extra):
        return self.client.put(
            f"/api/cars/{self.car.id}/",
            {
                "name": "Car",
                "base_rate": "100",
                "extra_km_rate": "2",
                "extra_hr_rate": "3",
                **extra,
            },
            format="json",
        )

    def test_any_sketchfab_form_is_saved_the_same_way(self):
        for typed in (
            SAVED,
            f"{SAVED}/embed?autostart=1",
            f"https://sketchfab.com/3d-models/toyota-innova-reborn-{ID}",
            f'<iframe src="https://sketchfab.com/models/{ID}/embed"></iframe>',
        ):
            res = self.put(model_url=typed)
            self.assertEqual(res.status_code, 200, res.data)
            self.assertEqual(res.data["model_url"], SAVED, typed)

    def test_other_links_are_refused(self):
        for typed in (
            f"https://evil.example/models/{ID}",
            f"https://sketchfab.com.evil.example/models/{ID}",
            "javascript:alert(1)",
            "https://sketchfab.com/Naudaff3D",
        ):
            res = self.put(model_url=typed)
            self.assertEqual(res.status_code, 400, typed)
            self.assertIn("model_url", res.data)

    def test_the_link_is_optional_and_can_be_cleared(self):
        self.put(model_url=SAVED)
        self.assertEqual(self.put().data["model_url"], SAVED)
        self.assertEqual(self.put(model_url="").data["model_url"], "")
