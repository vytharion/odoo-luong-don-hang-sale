# -*- coding: utf-8 -*-
from odoo import api, fields, models


WORKFLOW_STAGES = [
    ("quotation", "Quotation"),
    ("quotation_sent", "Quotation Sent"),
    ("sales_order", "Sales Order"),
    ("invoiced_partial", "Partially Invoiced"),
    ("invoiced", "Fully Invoiced"),
    ("paid", "Paid"),
    ("cancel", "Cancelled"),
]


class SaleOrder(models.Model):
    """Extend sale.order with a workflow_stage badge driven by the document
    state + the invoice / payment status. The field is computed and NOT
    stored — it is read off the in-memory record graph on every access. If
    the field appears in any reporting filter or sorted tree column, add
    `store=True` AND a sensible recompute trigger via @api.depends.
    """

    _inherit = "sale.order"

    workflow_stage = fields.Selection(
        selection=WORKFLOW_STAGES,
        string="Workflow Stage",
        compute="_compute_workflow_stage",
        help="Human-friendly view of where this order sits in the "
             "Quotation -> Sales Order -> Invoice -> Payment pipeline.",
    )

    @api.depends("state", "invoice_status", "invoice_ids.payment_state")
    def _compute_workflow_stage(self):
        for order in self:
            order.workflow_stage = self._derive_stage(order)

    @staticmethod
    def _derive_stage(order):
        """Pure helper — easy to unit test without touching the ORM cursor."""
        if order.state == "cancel":
            return "cancel"
        if order.state == "draft":
            return "quotation"
        if order.state == "sent":
            return "quotation_sent"
        # state in ('sale', 'done') from this point on.
        if order.invoice_status == "no":
            return "sales_order"
        if order.invoice_status == "to invoice":
            return "sales_order"
        # invoice_status == 'invoiced' — check payment side.
        payment_states = order.invoice_ids.mapped("payment_state")
        if payment_states and all(s in ("paid", "in_payment") for s in payment_states):
            return "paid"
        if any(s == "partial" for s in payment_states):
            return "invoiced_partial"
        return "invoiced"
