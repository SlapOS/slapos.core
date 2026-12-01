portal = context.getPortalObject()
payment_transaction = context

current_user = portal.portal_membership.getAuthenticatedMember().getUserValue()
if current_user is None:
  person_relative_url = payment_transaction.getRelativeUrl()
else:
  person_relative_url = current_user.getRelativeUrl()

with portal.ERP5Site_createShadowUserContextManager():

  vads_url_dict = payment_transaction.PaymentTransaction_getVADSUrlDict()

  _ , transaction_id = payment_transaction.PaymentTransaction_getPayzenId()
  vads_url_already_registered = vads_url_dict.pop('vads_url_already_registered')
  if transaction_id is not None:
    return context.REQUEST.RESPONSE.redirect(vads_url_already_registered)

  system_event = payment_transaction.PaymentTransaction_createPayzenEvent(
    title='User navigation script for %s' % payment_transaction.getTitle(),
    destination_section=person_relative_url,
  )

  system_event.generateManualPaymentPage(
    **vads_url_dict
  )

  return system_event.contentValues(
    portal_type="Payzen Event Message")[0].getTextContent()
