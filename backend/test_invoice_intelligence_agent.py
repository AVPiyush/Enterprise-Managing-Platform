
from app.services.invoice_intelligence_agent import (
    invoice_intelligence_agent,
)


def test_invoice_intelligence_agent():
    sample_invoice = """
    Invoice Number: INV-TEST-001
    Vendor: Example Office Supplies
    Invoice Date: 2026-11-12
    Due Date: 2026-12-12
    PO Number: PO-TEST-001
    Currency: USD
    Subtotal: 1000.00
    Tax: 100.00
    Total: 1100.00
    """

    result = invoice_intelligence_agent.run(sample_invoice)

    print(result)

    assert result["agent"] == "invoice_intelligence_agent"
    assert result["invoice_data"]["invoice_number"] == "INV-TEST-001"
    assert result["validation_status"] == "validated"
    assert result["missing_fields"] == []
    assert result["validation_issues"] == []


if __name__ == "__main__":
    test_invoice_intelligence_agent()
