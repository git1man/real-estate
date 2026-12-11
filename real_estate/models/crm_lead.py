
from odoo import models, fields, api
from odoo.exceptions import UserError
class CrmLead(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type')

    is_tenant_created = fields.Boolean(
        string='Tenant Created',
        default=False
    )

    phone = fields.Char(string='Phone')

    def toggle_active(self):
        res = super().toggle_active()

        for rec in self:
            rec.write({
                'description': 'restored lesgooooo'
            })

        return res

    def create_tenant(self):
        tenants = self.env['real_estate.tenant']

        for rec in self:
            if not rec.is_tenant_created:

                tenant = tenants.create({
                    'name': rec.name,
                    'property_type': rec.property_type,
                    'email': rec.email_from,
                    'phone': rec.phone,
                })

                rec.is_tenant_created = True

                print('My tenant:', tenant.id)

        return True
    def write(self,vals):
        if vals.get('expected_revenue') > 5000:
            vals['description'] = f'Expected Revenue: {vals['expected_revenue']}'

        else: 
            raise UserError('Expected revenue must be > 5000')
        return super(CrmLead, self).write(vals)