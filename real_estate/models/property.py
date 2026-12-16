from odoo import models, fields, api

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'
    occupied = fields.Boolean(string='Occupied', default=False, index=True)
    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='Square Feet')
    agent_id = fields.Many2one('res.users', string='Agent')
    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')    
    lease_count = fields.Integer(
    string='Lease Count',
    compute='_compute_lease_count'
    )
    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    bathrooms = fields.Integer(string='Bathrooms')
    created_date = fields.Date(string='Created Date', default=fields.Date.today, readonly=True)
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Security Deposit')
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})

    def mark_as_occupied(self):
        """Mark property as occupied"""
        for record in self:
            record.write({
                'occupied': False,
                "description":record.name
                
            })


    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        print("Available Properties:", available_properties.mapped('name'))  
        for record in self:
            record.write({
                "description":available_properties.mapped('name')   
                
            })


    def copy(self,default=None):
        default = dict(default or {})
        default.update({'price':False})
        return super().copy(default)

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda l: l.state not in ('expired', 'cancelled')
            )

            record.monthly_revenue = sum(
                active_leases.mapped('monthly_rent')
            )

    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for rec in self:
            rec.lease_count = len(rec.lease_ids)

    def action_view_leases(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Property Leases',
            'res_model': 'real_estate.lease',
            'view_mode': 'tree,form',
            'domain': [('property_id', '=', self.id)],
            'target': 'new',
        }