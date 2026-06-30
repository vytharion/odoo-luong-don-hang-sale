# -*- coding: utf-8 -*-
{
    "name": "Sale Workflow Demo",
    "version": "19.0.1.0.0",
    "summary": "Walk the Quotation -> Sales Order -> Invoice -> Payment flow "
               "with a computed stage badge, auto-invoice toggle, and "
               "payment follow-up scheduled action.",
    "description": """
Sale Workflow Demo
==================

Companion module for the article series at
https://odoo.nicedx.com/odoo-luong-don-hang-sale/

Features:
 * Computed workflow_stage field on sale.order
 * Optional auto-invoice on order confirmation
 * Scheduled action: payment follow-up for overdue invoices
""",
    "author": "vytharion",
    "website": "https://odoo.nicedx.com",
    "license": "LGPL-3",
    "category": "Sales/Sales",
    "depends": [
        "sale_management",
        "account",
        "mail",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/sale_order_views.xml",
        "data/ir_cron.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
