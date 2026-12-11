from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    
    is_tenant = fields.Boolean(
        string='Is Tenant',
        default=False
    )

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    def toggle_active(self):
        res = super(ResPartner, self).toggle_active()   
        for rec in self:
            rec.write({'comment': 'restored lesgooooo'})
            print("name is", self.name)
        return res  