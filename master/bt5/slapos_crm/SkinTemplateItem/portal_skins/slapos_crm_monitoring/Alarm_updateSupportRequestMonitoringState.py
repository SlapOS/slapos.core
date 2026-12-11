portal = context.getPortalObject()

monitoring_service_uid_list = [
  brain.uid
  for brain in portal.portal_catalog(
    portal_type='Service',
    reference='CRMMON%',
  )
]
portal.portal_catalog.searchAndActivate(
    portal_type='Support Request',
    simulation_state=['submitted', 'validated', 'suspended'],
    resource__uid=monitoring_service_uid_list,
    causality__portal_type=["Instance Tree"],
    method_id='SupportRequest_updateMonitoringState',
    activate_kw={'tag': tag, 'priority': 2}
  )

context.activate(after_tag=tag).getId()
