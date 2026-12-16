from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class PaymentsPortal(CustomerPortal):
    def _prepare_portal_layout_values(self):
        values = super(PaymentsPortal, self)._prepare_portal_layout_values()
        tenant = request.env['real_estate.tenant'].sudo().search([
            ('user_id', '=', request.env.user.id)
        ], limit=1)
        payment_count = 0
        if tenant:
            payment_count = request.env['lease.payment'].sudo().search_count([
                ('lease_id.tenant_id', '=', tenant.id)
            ])
        values.update({
            'payment_count': payment_count,
            'tenant': tenant,
        })
        return values

    @http.route(['/my/payments', '/my/payments/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_payments(self, page=1, **kw):
        values = self._prepare_portal_layout_values()
        tenant = values.get('tenant')
        if not tenant:
            values.update({
                'payments': request.env['lease.payment'].sudo().browse(),
            })
            return request.render('real_estate.portal_my_payments', values)

        payments = request.env['lease.payment'].sudo().search([
            ('lease_id.tenant_id', '=', tenant.id)
        ], order='due_date desc, id desc')
        values.update({
            'payments': payments,
        })
        return request.render('real_estate.portal_my_payments', values)
