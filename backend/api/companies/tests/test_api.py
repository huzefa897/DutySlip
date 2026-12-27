from api.common.testing import Base


class CompanyContractTests(Base):
    def test_company_fields_and_referenced_company_is_kept(self):
        url = f"/api/companies/{self.company.id}/"
        self.assertEqual(
            self.client.get(url).data,
            {
                "id": self.company.id,
                "name": "A",
                "abn": "1",
            },
        )
        self.assertEqual(len(self.client.get("/api/companies/").data), 2)
        self.make_duty_slip()
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 400)
        self.assertIn("used in existing records", response.data["error"])

    def test_guest_list(self):
        url = f"/api/companies/{self.company.id}/guests/"
        self.assertEqual(
            self.client.get(url).data, [{"id": self.guest.id, "name": "Guest"}]
        )
        response = self.client.post(url, {"name": "Guest"}, format="json")
        self.assertEqual(response.status_code, 200)

    def test_the_second_guest_address_is_gone(self):
        url = f"/api/companies/{self.company.id}/invoice-guests/"
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_create_update_invalid_and_missing(self):
        url = "/api/companies/"
        created = self.client.post(url, {"name": "C", "abn": "3"}, format="json")
        self.assertEqual(created.status_code, 201)
        detail = f"{url}{created.data['id']}/"
        changed = self.client.put(detail, {"name": "Z", "abn": "3"}, format="json")
        self.assertEqual((changed.status_code, changed.data["name"]), (200, "Z"))
        self.assertIn("name", self.client.post(url, {}, format="json").data)
        self.assertEqual(self.client.put(detail, {}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        missing = self.client.get(detail)
        self.assertEqual(
            (missing.status_code, missing.data["error"]), (404, "Company not found")
        )
