from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import date


class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(
        required=True,
        string='Reference',
        readonly=True,
        default='New',
        tracking=True,
    )
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease', domain="[('state','not in', ['draft','cancelled'])]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for record in self:
            record.total_cost = record.actual_cost * 1.30

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals.get('name') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'maintenance.request'
                ) or 'New'
        return super().create(vals_list)

    # @api.onchange('scheduled_date')

    def write(self, vals):
        res = super().write(vals)

        for rec in self:
            if rec.scheduled_date and rec.scheduled_date < date.today():
                raise UserError("Scheduled date cannot be in the past.")

        return res
