portal = context.getPortalObject()
payment_transaction = context

with portal.ERP5Site_createShadowUserContextManager():
  if (payment_transaction.getPaymentMode() == "wechat"):
    return payment_transaction.PaymentTransaction_redirectToManualWechatPayment()
  elif (payment_transaction.getPaymentMode() == "payzen"):
    return payment_transaction.PaymentTransaction_redirectToManualPayzenPayment()
  else:
    return payment_transaction.PaymentTransaction_triggerPaymentCheckAlarmAndRedirectToPanel(result="contact_us")
