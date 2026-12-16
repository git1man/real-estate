from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    @http.route([
        '/Tenant',
    ], type='http', auth='public', website=True)
    def tenant_listing(self, **kw):
        domain = [('active', '=', True)]

        name = kw.get('name')
        city = kw.get('city')
        property_type = kw.get('property_type')

        if name:
            domain.append(('name', 'ilike', name))
        if city:
            domain.append(('city', 'ilike', city))
        if property_type:
            domain.append(('property_type', '=', property_type))

        Tenant = request.env['real_estate.tenant'].sudo()
        tenants = Tenant.search(domain, order='name asc', limit=20)
        property_types = [
            {'id': value, 'name': label}
            for value, label in Tenant._fields['property_type'].selection
        ]

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'property_types': property_types,
            'search_filters': kw,
        })