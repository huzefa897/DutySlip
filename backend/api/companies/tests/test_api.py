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
        self.make_trip()
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 400)
        self.assertIn("used in existing records", response.data["error"])

    def test_both_guest_lists(self):
        for path in ("parties", "invoice-parties"):
            url = f"/api/companies/{self.company.id}/{path}/"
            self.assertEqual(
                self.client.get(url).data, [{"id": self.party.id, "name": "Guest"}]
            )
            response = self.client.post(url, {"name": "Guest"}, format="json")
            self.assertEqual(response.status_code, 200)
