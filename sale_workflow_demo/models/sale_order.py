# -*- coding: utf-8 -*-
from odoo import models


class SaleOrder(models.Model):
    """Lesson 1: bare extension stub. Lesson 2 adds workflow_stage."""

    _inherit = "sale.order"
