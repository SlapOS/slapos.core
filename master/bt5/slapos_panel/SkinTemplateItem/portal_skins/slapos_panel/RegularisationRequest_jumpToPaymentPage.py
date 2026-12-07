web_site = context.getWebSectionValue()
assert web_site is not None

ticket = context
invoice_list = ticket.RegularisationRequest_getInvoiceList()

if not invoice_list:
  raise NotImplementedError('No invoice found')

return web_site.restrictedTraverse(invoice_list[0].getRelativeUrl()).Base_createExternalPaymentTransactionFromOutstandingAmountAndRedirect()
