# -*- coding: utf-8 -*-
import logging

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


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

    Lesson 3 layers on `auto_invoice_on_confirm` — a per-order toggle that
    creates a draft invoice the moment the user clicks Confirm. Implemented
    as a small override of action_confirm so that the standard flow runs to
    completion first; if the invoice draft step raises, the confirmation
    still sticks and the user sees a non-fatal warning.
    """

    _inherit = "sale.order"

    workflow_stage = fields.Selection(
        selection=WORKFLOW_STAGES,
        string="Workflow Stage",
        compute="_compute_workflow_stage",
        help="Human-friendly view of where this order sits in the "
             "Quotation -> Sales Order -> Invoice -> Payment pipeline.",
    )

    auto_invoice_on_confirm = fields.Boolean(
        string="Auto-Invoice on Confirm",
        default=False,
        help="If checked, confirming this order will also create a draft "
             "invoice. Useful for prepayment / cash-on-delivery flows.",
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
        if order.invoice_status == "no":
            return "sales_order"
        if order.invoice_status == "to invoice":
            return "sales_order"
        payment_states = order.invoice_ids.mapped("payment_state")
        if payment_states and all(s in ("paid", "in_payment") for s in payment_states):
            return "paid"
        if any(s == "partial" for s in payment_states):
            return "invoiced_partial"
        return "invoiced"

    def action_confirm(self):
        """Standard confirm + opt-in draft invoice creation."""
        result = super().action_confirm()
        candidates = self.filtered(lambda o: o.auto_invoice_on_confirm)
        if candidates:
            candidates._create_draft_invoice_safe()
        return result

    def _create_draft_invoice_safe(self):
        """Wrap _create_invoices so a single failed order does NOT roll the
        entire confirmation batch back. Failures land in the chatter."""
        for order in self:
            try:
                order._create_invoices(final=False)
                order.message_post(
                    body="Draft invoice auto-created on confirmation.",
                    message_type="notification",
                )
            except Exception as exc:
                _logger.exception(
                    "auto-invoice failed for SO %s: %s", order.name, exc
                )
                order.message_post(
                    body=(
                        "Auto-invoice on confirm failed: %s. "
                        "Please create the invoice manually."
                    ) % exc,
                    message_type="notification",
                )
