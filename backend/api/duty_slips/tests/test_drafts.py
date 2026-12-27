from api.backups.export import get_backup_data
from api.backups.restore import restore_backup
from api.common.testing import Base
from api.models import AuditEntry, DutySlip, DutySlipDraft

URL = "/api/duty-slip-drafts/"
DATA = {"form": {"company": 1, "guest_name": "Ann"}, "companyName": "A"}


class DraftTests(Base):
    def save(self, key="abc123def", data=DATA):
        return self.client.put(f"{URL}{key}/", {"data": data}, format="json")

    def test_saving_creates_then_updates_one_draft(self):
        self.assertEqual(self.save().status_code, 201)
        res = self.save(data={"form": {"company": 2}})

        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["id"], "abc123def")
        self.assertEqual(res.data["data"], {"form": {"company": 2}})
        self.assertEqual(
            self.client.get(f"{URL}abc123def/").data["data"], res.data["data"]
        )
        self.assertEqual(DutySlipDraft.objects.count(), 1)
        # Autosaving is not a logged change, and makes no duty slip
        self.assertEqual(AuditEntry.objects.count(), 0)
        self.assertEqual(DutySlip.objects.count(), 0)

    def test_list_is_paged_newest_first(self):
        for number in range(12):
            self.save(f"draft{number:04d}")
        self.save("draft0000", {"form": {}})

        first = self.client.get(URL).data
        self.assertEqual(len(first["results"]), 10)
        self.assertEqual(first["results"][0]["id"], "draft0000")
        self.assertEqual(first["results"][1]["id"], "draft0011")
        self.assertTrue(first["next"])
        second = self.client.get(URL, {"page": 2}).data
        self.assertEqual(len(second["results"]), 2)
        self.assertIsNone(second["next"])

    def test_discarding_hides_it_for_good_and_is_logged(self):
        self.save()

        self.assertEqual(self.client.delete(f"{URL}abc123def/").status_code, 204)

        self.assertEqual(self.client.get(URL).data["results"], [])
        self.assertEqual(self.client.get(f"{URL}abc123def/").status_code, 404)
        self.assertEqual(DutySlipDraft.all_objects.count(), 1)
        entry = AuditEntry.objects.get()
        self.assertEqual(
            (entry.action, entry.record_type), ("deleted", "duty_slip_draft")
        )
        # A late autosave must not bring it back
        self.assertEqual(self.save().status_code, 409)
        self.assertEqual(self.client.delete(f"{URL}abc123def/").status_code, 404)

    def test_bad_input_is_refused(self):
        for data in ("text", ["list"], {"form": {"notes": "x" * 20000}}):
            res = self.save(data=data)
            self.assertEqual(res.status_code, 400, str(data)[:20])
            self.assertIn("data", res.data)
        self.assertEqual(self.save("x" * 41).status_code, 404)
        self.assertEqual(DutySlipDraft.all_objects.count(), 0)

    def test_drafts_survive_backup_and_restore(self):
        self.save()
        backup = get_backup_data()
        saved = DutySlipDraft.objects.get().updated_at
        DutySlipDraft.all_objects.all().delete()

        restore_backup(backup)

        draft = DutySlipDraft.objects.get()
        self.assertEqual(draft.data, DATA)
        # The backup keeps milliseconds
        self.assertLess(abs((draft.updated_at - saved).total_seconds()), 0.01)
        self.save("second123")
