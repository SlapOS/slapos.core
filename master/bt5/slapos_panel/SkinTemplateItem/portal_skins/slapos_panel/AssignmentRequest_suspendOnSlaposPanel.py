from Products.ERP5Type.Message import translateString
assignment_request = context
portal = context.getPortalObject()

actor = assignment_request.getDestinationDecisionValue()

if assignment_request.getFunction() == 'customer':
  # Search existing instance
  if (len(portal.portal_catalog(
    portal_type='Instance Tree',
    validation_state='validated',
    follow_up__uid=assignment_request.getDestinationProjectUid(),
    destination_section__uid=actor.getUid(),
    limit=1
  )) == 1):
    return context.Base_redirect(
      keep_items={
        'portal_status_message': translateString('User has an existing instance'),
        'portal_status_level': 'error'
      }
    )

assignment_request.suspend()

return context.Base_redirect(
  keep_items={
    'portal_status_message': translateString('Assignment will be closed'),
  }
)
