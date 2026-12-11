portal = context.getPortalObject()

assert context.getPortalType() == 'Project', "context is not a project"
limit = int(portal.portal_preferences.getPreferredSupportRequestCreationLimit(5))

monitoring_service_uid_list = [
  brain.uid
  for brain in portal.portal_catalog(
    portal_type='Service',
    reference='CRMMON%',
  )
]

kw = {
  'limit': limit,
  'portal_type': 'Support Request',
  'simulation_state': ["validated", "submitted", "suspended"],
  'source_project__uid': context.getUid(),
  'resource__uid': monitoring_service_uid_list
}

return limit <= int(portal.portal_catalog.countResults(**kw)[0][0])
