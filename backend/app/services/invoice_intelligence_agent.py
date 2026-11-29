
from datetime import date
from decimal import Decimal, InvalidOperation

from app.services.invoice_extraction_service import extract_invoice_fields


class InvoiceIntelligenceAgent:
    """
    Specialized agent for extracting and validating invoice information.
    """

    REQUIRED_FIELDS = [
        "invoice_number",
        "vendor_name",
        "invoice_date",
        "purchase_order_number",
        "currency",
        "subtotal",
        "tax_amount",
        "total_amount",
    ]

    MONETARY_FIELDS = [
        "subtotal",
        "tax_amount",
        "total_amount",
    ]

    def run(self, document_text: str) -> dict:
        if not document_text or not document_text.strip():
            raise ValueError("Invoice document text is empty")

        # 1. Extract invoice information using the existing LLM service.
        invoice_data = extract_invoice_fields(document_text)

        # 2. Validate extracted fields.
        missing_fields = []
        validation_issues = []

        for field in self.REQUIRED_FIELDS:
            value = invoice_data.get(field)

            if value is None or str(value).strip() == "":
                missing_fields.append(field)

        # 3. Validate invoice and due dates.
        for field in ["invoice_date", "due_date"]:
            value = invoice_data.get(field)

            if value is not None:
                try:
                    date.fromisoformat(str(value))
                except ValueError:
                    validation_issues.append(
                        f"Invalid date format for {field}: {value}"
                    )

        # 4. Validate monetary values.
        monetary_values = {}

        for field in self.MONETARY_FIELDS:
            value = invoice_data.get(field)

            if value is None:
                continue

            try:
                amount = Decimal(str(value))

                if not amount.is_finite():
                    raise InvalidOperation

                if amount < 0:
                    validation_issues.append(
                        f"Negative monetary value for {field}"
                    )

                monetary_values[field] = amount

            except (InvalidOperation, ValueError):
                validation_issues.append(
                    f"Invalid monetary value for {field}: {value}"
                )

        # 5. Check basic invoice arithmetic when all amounts are valid.
        if all(
            field in monetary_values
            for field in self.MONETARY_FIELDS
        ):
            expected_total = (
                monetary_values["subtotal"]
                + monetary_values["tax_amount"]
            )

            actual_total = monetary_values["total_amount"]

            if abs(expected_total - actual_total) > Decimal("0.02"):
                validation_issues.append(
                    "Subtotal plus tax does not match total amount. "
                    "Other invoice adjustments may explain the difference."
                )

        # 6. Determine validation status.
        if missing_fields or validation_issues:
            status = "requires_review"
        else:
            status = "validated"

        return {
            "agent": "invoice_intelligence_agent",
            "invoice_data": invoice_data,
            "validation_status": status,
            "missing_fields": missing_fields,
            "validation_issues": validation_issues,
        }


invoice_intelligence_agent = InvoiceIntelligenceAgent()
