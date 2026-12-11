from odoo import models, fields, api
from odoo.exceptions import UserError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Lease Reference', required=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        tracking=True,
        index=True
    )
    notes = fields.Text(string="Notes")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)
    start_date = fields.Date(string="Start Date", readonly=True, tracking=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
    created_by=fields.Many2one('res.users', string='Created By')

    @api.onchange('property_id')
    def _onchange_property_id(self):
        """Show the property price as the monthly rent in the form."""
        if self.property_id:
            self.monthly_rent = self.property_id.price

    def make_active(self):
        for record in self:
            record.state = 'active'

    def make_at_risk(self):
        for record in self:
            record.state = 'at_risk'

    def make_draft(self):
        for record in self:
            record.state = 'draft'

    def get_tenant_name(self):
        if self.env.user.has_group('real_estate.group_tenant_manager'):
            for record in self:
                record.write({
                    "notes": record.tenant_id.name
                })

    @api.model_create_multi
    def create(self, vals_list):
        """Generate lease reference and populate lease information."""
        # self._module is the technical name of the module this model lives in,
        # so this resolves to e.g. 'real_estate.group_tenant_manager'
        is_manager = self.env.user.has_group(f'{self._module}.group_tenant_manager')

        for vals in vals_list:
            property_record = self.env['real_estate.property'].browse(vals.get('property_id'))
            tenant_record = self.env['real_estate.tenant'].browse(vals.get('tenant_id'))

            price = property_record.price or 0.0
            tenant_name = tenant_record.name or ''

            if price <= 0:
                raise UserError('Monthly rent has to be larger than zero')

            vals['monthly_rent'] = price
            vals['name'] = (
                self.env['ir.sequence'].next_by_code('real_estate.lease')
                or 'New'
            )
            vals['start_date'] = fields.Date.today()
            vals['deposit_paid'] = price * (0.2 if is_manager else 0.1)
            vals['notes'] = (
                f"Tenant: {tenant_name}\n"
                f"Property: {property_record.name or ''}\n"
                f"Monthly Rent: {price}"
            )

        return super().create(vals_list)