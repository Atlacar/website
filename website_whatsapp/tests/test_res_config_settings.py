# Copyright 2025 Studio73 - Eugenio Micó <eugenio@studio73.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests import tagged

from odoo.addons.base.tests.common import BaseCommon


# post_install: at_install, partners created in setUpClass miss defaults of
# modules loaded later (e.g. purchase_stock's NOT NULL res_partner.group_rfq).
@tagged("post_install", "-at_install")
class TestResConfigSettings(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.website = cls.env["website"].create({"name": "Test Website"})
        cls.config = cls.env["res.config.settings"].create(
            {
                "website_id": cls.website.id,
            }
        )

    def _as_admin(self, record):
        # Website records are only writable by website editors/admins in 20
        return record.with_user(self.env.ref("base.user_admin"))

    def test_compute_whatsapp_enabled(self):
        config = self._as_admin(self.config)
        website = self._as_admin(self.website)
        self.assertFalse(config.whatsapp_enabled)
        website.update({"whatsapp_number": "34600111222"})
        config.invalidate_recordset()
        self.assertTrue(config.whatsapp_enabled)
        website.update({"whatsapp_number": False})
        config.invalidate_recordset()
        self.assertFalse(config.whatsapp_enabled)

    def test_inverse_whatsapp_enabled(self):
        config = self._as_admin(self.config)
        website = self._as_admin(self.website)
        website.invalidate_recordset()
        config.invalidate_recordset()
        config.whatsapp_enabled = False
        self.assertFalse(website.whatsapp_number)

    def test_whatsapp_number_validation(self):
        website = self._as_admin(self.website)
        # 10 digits = Mexican number without its country prefix (read as +55)
        for number in ("5591894457", "+52 55 9189 4457", "1234567890123456"):
            with self.assertRaises(ValidationError):
                website.whatsapp_number = number
        website.whatsapp_number = "525591894457"

    def test_onchange_normalizes_number(self):
        config = self.config.new({"whatsapp_number": "+52 (55) 9189-4457"})
        config._onchange_whatsapp_number()
        self.assertEqual(config.whatsapp_number, "525591894457")
