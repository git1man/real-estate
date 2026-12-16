# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','crm','mail','website','portal'],

    # always loaded
    'data': [
        'security/propery_security.xml',
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/property_templates.xml',
        'views/templates.xml',
        'views/property_views.xml',
        'views/tenant.xml',
        'views/crm_custom.xml',
        'wizard/maintenance_wizard.xml',
        'wizard/payment_wizard.xml',
        'views/lease.xml',
        'views/contacts.xml',
        'views/lease_payments.xml',
        'views/payment_methods.xml',
        'views/maintenance_request.xml',
        'views/tenant_template.xml',
        'data/website_menu_data.xml',
        'data/data.xml',
        'views/menu.xml',
        'views/payments_portal.xml',
        'views/portal_templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

