from odoo import models, fields, api


class LeasePaymentWizard(models.TransientModel):
    _name = 'lease.payment.wizard'
    _description = 'Lease Payment Wizard'

    lease_id = fields.Many2one(
        'real_estate.lease',
        string='Lease',
        required=True,
        readonly=True
    )

    due_date = fields.Date(
        string='Due Date',
        required=True,
        default=fields.Date.today
    )
    
    amount = fields.Float(
        string='Amount Due',
        required=True
    )

    payment_date = fields.Date(string='Payment Date')

    payment_method_id = fields.Many2one(
        'payment.methods',
        string='Payment Method'
    )

    def action_create_payment(self):
        self.ensure_one()
        
        payment = self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'payment_method_id': self.payment_method_id.id,
        })

        return {
            'type': 'ir.actions.act_window_close',
            'res_model': 'lease.payment',
            'res_id': payment.id,
            'views': [(False, 'form')],
            'target': 'current',
        }