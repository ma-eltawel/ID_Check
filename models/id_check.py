from odoo import models, fields, api, exceptions
from odoo.exceptions import ValidationError
from datetime import datetime

class IDCheck(models.Model):
    _name='id.check'
    _description='ID Check'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(required=1)
    national_id = fields.Char(required=1, size=14)
    age = fields.Char(readonly=1)
    birthday_date = fields.Date(readonly=1)
    country = fields.Many2one('res.country', readonly=1)
    state = fields.Many2one('res.country.state', readonly=1)
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female')], readonly=1)
    birthday_place = fields.Char(readonly=1)
    active = fields.Boolean(default=1)
    status = fields.Selection([
        ('new', 'New'),
        ('done', 'Done')
    ], default='new', readonly=1)

    def get_details(self):
        for rec in self:
            if rec.status == 'done':
                return
            rec._valid_id()
            n_id = rec.national_id

            rec.birthday_date = b_date = rec.get_birthday_date(n_id).date()
            today = datetime.today()

            rec.age = datetime.today().year - b_date.year - ((today.month, today.day) < (b_date.month, b_date.day))

            rec.gender = 'male' if int(n_id[12]) % 2 else 'female'

            rec.country, rec.state, rec.birthday_place = rec.get_country(n_id)

            rec.status = 'done'

    def get_birthday_date(self, n_id):
        n_id = n_id
        if n_id[0] == '2':
            b_date = '19'
        elif n_id[0] == '3':
            b_date = '20'
        else:
            raise ValidationError('Invalid National ID!!')

        b_date += n_id[1:7]
        try:
            b_date = datetime.strptime(b_date, "%Y%m%d")
        except Exception:
            raise ValidationError('Invalid National ID!!')

        return b_date

    def get_country(self, n_id):
        n_id = n_id
        state_code = {
            '01': 'C',
            '02': 'ALX',
            '03': 'PTS',
            '04': 'SUZ',
            '11': 'DT',
            '12': 'DK',
            '13': 'SHR',
            '14': 'KB',
            '15': 'KFS',
            '16': 'GH',
            '17': 'MNF',
            '18': 'BH',
            '19': 'IS',
            '21': 'GZ',
            '22': 'BNS',
            '23': 'FYM',
            '24': 'MN',
            '25': 'AST',
            '26': 'SHG',
            '27': 'KN',
            '28': 'LX',
            '29': 'ASN',
            '31': 'BA',
            '32': 'WAD',
            '33': 'MT',
            '34': 'SIN',
            '35': 'JS',
        }
        code = state_code.get(n_id[7:9])

        if code:
            country = self.env['res.country'].search([('code', '=', 'EG')], limit=1)
            state = self.env['res.country.state'].search([
                ('code', '=', code),
                ('country_id.code', '=', 'EG')
            ], limit=1)
            birthday_place = state.name
        else:
            country = state = False
            if n_id[7:9] == '88':
                birthday_place = 'Born abroad'
            else:
                raise ValidationError('Invalid National ID!!')

        return country, state, birthday_place
    @api.constrains('national_id')
    def _valid_id(self):
        for rec in self:
            n_id = rec.national_id
            if not n_id.isdigit() or len(n_id) != 14:
                raise ValidationError('Invalid National ID!!')