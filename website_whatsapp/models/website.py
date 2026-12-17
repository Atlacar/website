# Copyright 2022 Studio73 - Ioan Galan <ioan@studio73.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError

try:
    import phonenumbers
except ImportError:  # optional, as in Odoo core
    phonenumbers = None


class Website(models.Model):
    _inherit = "website"

    whatsapp_number = fields.Char(string="WhatsApp number")
    whatsapp_text = fields.Char(
        "Default text for Whatsapp",
        help="Default text to send as message",
    )
    whatsapp_track_url = fields.Boolean(
        "Track URL",
        help="Indicate in the user's message the URL of the page from which it "
        "was sent",
    )

    @api.constrains("whatsapp_number")
    def _check_whatsapp_number(self):
        """wa.me only understands digits in international format: a number
        without its country prefix silently opens a chat with someone else."""
        for website in self:
            number = website.whatsapp_number
            if not number:
                continue
            valid = number.isdigit() and len(number) <= 15
            if valid and phonenumbers:
                try:
                    valid = phonenumbers.is_valid_number(
                        phonenumbers.parse(f"+{number}")
                    )
                except phonenumbers.NumberParseException:
                    valid = False
            if not valid:
                raise ValidationError(
                    self.env._(
                        "The WhatsApp number %(number)s is not a valid "
                        "international number. Enter digits only, starting "
                        "with the country prefix (no +, spaces or leading "
                        "zeros).",
                        number=number,
                    )
                )

    @api.model
    def _normalize_whatsapp_number(self, number):
        return re.sub(r"\D", "", number or "") or False
