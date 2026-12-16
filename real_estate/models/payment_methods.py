from odoo import models, fields, api

class PaymentMethods(models.Model):
    _name = 'payment.methods'

    name = fields.Char(string='Paiment Method', required=True)
