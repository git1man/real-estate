from odoo import models, fields, api
from odoo.exceptions import UserError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Reference',
        required=True,
        readonly=True,
        default='New')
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
    payment_ids = fields.One2many(
    'lease.payment',
    'lease_id',
    string='Payments'
    )
    total_payment = fields.Float(
    string='Total Payments',
    compute='_compute_total_payment'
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
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration')
    paid_amount = fields.Float(string='Paid Amount')
    is_active = fields.Boolean(
        string='Currently Active',
        compute='_compute_is_active'
    )

    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )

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

    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False

    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
        """Set deposit as one month rent."""
        if self.monthly_rent and not self.deposit_paid:
            self.deposit_paid = self.monthly_rent

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0

    @api.onchange('property_id')
    def _onchange_property_id(self):
        """Show the property price as the monthly rent in the form."""
        if self.property_id:
            self.monthly_rent = self.property_id.price

    @api.depends('payment_ids.amount','payment_ids')
    def _compute_total_payment(self):
        for rec in self:
            rec.total_payment = sum(rec.payment_ids.mapped('amount'))