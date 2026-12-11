from odoo import models, fields, api
from datetime import date
from odoo.exceptions import UserError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Real Estate Tenant'
    _order = 'name asc'

    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    property_id = fields.Many2one('real_estate.property', string='Property')
    age = fields.Integer(
        string='Age',
        readonly=True,
    )
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type')

    def get_tenant_name(self):
        for record in self:
            if record.active:
                record.write({"notes": "is active"})
            else:
                record.write({"notes": record.name})

    @api.model
    def create(self, vals):
        """Calculate the age of the tenant based on date of birth."""
        if vals.get('date_of_birth'):
            birth_date = fields.Date.to_date(vals['date_of_birth'])
            today = date.today()
            vals['age'] = today.year - birth_date.year

        if not vals.get('email'):
            vals['notes'] = "Please enter the tenant email."
        return super().create(vals)
    
    def check_email(self):
        """Check whether the email field is populated or not."""
        for rec in self:
            if not rec.email:
                rec.write({"notes": "Enter tenant email"})

    def copy(self, default=None):
        self.ensure_one()
        if self.property_type == 'villa':
            raise UserError("You can't copy a villa")

        default = dict(default or {})
        default['notes'] = 'not villa'

        return super().copy(default)


