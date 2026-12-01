simulation_state = context.getSimulationState()

if simulation_state in ("cancelled", "deleted", "draft"):
  result = "Cancelled"

elif simulation_state in ("planned", "confirmed", "ordered", "started"):
  result = "Ongoing"

else:
  portal = context.getPortalObject()

  paid = context.SaleInvoiceTransaction_isLettered()

  if paid:
    result = "Paid"
  elif context.getTotalPrice() == 0:
    result = "Free!"
  else:
    result = "Unpaid"

    # Search to know if there are some payment waiting for confirmation
    payment = portal.portal_catalog.getResultValue(
      portal_type="Payment Transaction",
      simulation_state="started",
      causality__uid=context.getUid()
    )
    if payment is not None:
      with portal.ERP5Site_createShadowUserContextManager():
        # Check if mapping exists
        external_payment_id = payment.PaymentTransaction_getExternalPaymentId()

      if external_payment_id is not None:
        result = "Waiting for payment confirmation"

return context.Base_translateString(result)
