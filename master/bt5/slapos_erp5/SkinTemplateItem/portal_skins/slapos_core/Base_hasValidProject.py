project = None
kw = {"portal_type": "Project"}
if relation_category == 'source_project' \
        and context.getSourceProject("", **kw) != "" :
  project = context.getSourceProjectValue(**kw)
elif relation_category == 'destination_project' \
        and context.getDestinationProject("", **kw) != "":
  project = context.getDestinationProjectValue(**kw)
elif relation_category == 'follow_up' \
        and context.getFollowUp("", **kw) != "":
  project = context.getFollowUpValue(**kw)
elif relation_category == 'aggregate' \
        and context.getAggregate("") != "":
  project = context.getAggregateValue()
elif relation_category == 'aggregate_parent' \
        and context.getAggregate("") != "":
  project = context.getAggregateValue().getParentValue()

if project is not None:
  return project.getValidationState() != 'invalidated'

