from odoo import models, fields, api

class MaintenanceRequestWizard(models.TransientModel):
    _name = 'maintenance.request.wizard'
    _description = 'Maintenance Request Wizard'
    
    lease_id = fields.Many2one('real_estate.lease', required=True, readonly=True)
    property_id = fields.Many2one('real_estate.property', related='lease_id.property_id', readonly=True)
    name = fields.Char(
    string='Name',
    required=True
    )
    scheduled_date = fields.Date()
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    
    description = fields.Text(required=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    tenant_phone = fields.Char()
    
    def action_submit_request(self):
        self.ensure_one()
        
        maintenance_request = self.env['maintenance.request'].create({
            'name':self.name,
            'property_id': self.property_id.id,
            'lease_id': self.lease_id.id,
            'issue_type': self.issue_type,
            'description': self.description,
            'urgency': self.urgency,
            'scheduled_date': self.scheduled_date,
            'tenant_phone': self.tenant_phone,
            'state': 'submitted',
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Request Submitted',
                'message': 'Your maintenance request has been submitted successfully and the manager has been notified.',
                'type': 'success',
                'sticky': False,
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }