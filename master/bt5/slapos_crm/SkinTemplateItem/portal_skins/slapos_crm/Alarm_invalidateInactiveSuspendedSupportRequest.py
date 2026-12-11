from DateTime import DateTime
from Products.ZSQLCatalog.SQLCatalog import Query, NegatedQuery, SimpleQuery
from erp5.component.module.DateUtils import addToDate

portal = context.getPortalObject()
limit_date = addToDate(DateTime(), dict(month=-1))
monitoring_service_uid_list = [
  brain.uid
  for brain in portal.portal_catalog(
    portal_type='Service',
    reference='CRMMON%',
  )
]
portal.portal_catalog.searchAndActivate(
      portal_type="Support Request",
      simulation_state="suspended",
      strict_resource_uid=NegatedQuery(Query(strict_resource_uid=monitoring_service_uid_list)),
      modification_date=SimpleQuery(
        modification_date=limit_date,
        comparison_operator="<",
      ),
      method_id='SupportRequest_closeIfInactiveForAMonth',
      method_kw={"activate_kw": {'tag': tag, 'priority': 2}},
      activate_kw={'tag': tag, 'priority': 2}
      )
context.activate(after_tag=tag).getId()
