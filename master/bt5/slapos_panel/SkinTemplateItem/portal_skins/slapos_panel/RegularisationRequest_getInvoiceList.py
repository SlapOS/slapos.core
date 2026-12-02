portal = context.getPortalObject()
ticket = context

actor_relative_url = ticket.getDestination()
entity_relative_url = ticket.getDestinationSection()
price_currency_uid = ticket.getPriceCurrencyUid()

with portal.ERP5Site_createShadowUserContextManager():
  if not entity_relative_url:
    return []
  entity = portal.restrictedTraverse(entity_relative_url)

  return [x for x in entity.Entity_getOutstandingInvoiceList() if ((x.getDestination() == actor_relative_url) and (x.getPriceCurrencyUid() == price_currency_uid))]
