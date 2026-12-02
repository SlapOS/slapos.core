from zExceptions import Unauthorized
if REQUEST is not None:
  raise Unauthorized

portal = context.getPortalObject()
invoice = context

assert context.getPortalType() == 'Sale Invoice Transaction'

# The source_section/destination_section is usually not accessible
# from the user, So to not leak information, we rely on Shadow User
# to retrive the information rather them flex security.
with portal.ERP5Site_createShadowUserContextManager():
  document_list = invoice.getValueList(base_category)
  if not document_list:
    return {'title': ''}
  document = document_list[0]

  printout_dict = {
    'title': document.getTitle(),
    'default_address': document.getDefaultAddressText(),
    'default_region': document.getDefaultRegionTitle()
  }
  if document.getPortalType() == 'Organisation':
    printout_dict.update({
      "registration_code": document.getCorporateRegistrationCode(),
      "vat_code": document.getVatCode(),
      'corportate_name': document.getCorporateName()
    })

  return printout_dict
