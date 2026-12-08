project = None
kw = {"portal_type": "Project"}
if relation_category == 'source_project':
  if context.getSourceProject("", **kw) != "" :
    project = context.getSourceProjectValue(**kw)
elif relation_category == 'destination_project':
  if context.getDestinationProject("", **kw) != "":
    project = context.getDestinationProjectValue(**kw)
elif relation_category == 'follow_up':
  if context.getFollowUp("", **kw) != "":
    project = context.getFollowUpValue(**kw)
elif relation_category == 'aggregate':
  if context.getAggregate("") != "":
    project = context.getAggregateValue()
elif relation_category == 'aggregate_parent':
  if context.getAggregate("") != "":
    project = context.getAggregateValue().getParentValue()
else:
  raise ValueError('Unknown relation_category: %s' % relation_category)

if project is not None:
  return project.getValidationState() != 'invalidated'

