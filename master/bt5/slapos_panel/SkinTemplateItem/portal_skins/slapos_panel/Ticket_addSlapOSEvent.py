from Products.ERP5Type.Errors import UnsupportedWorkflowMethod

REQUEST = context.REQUEST
portal = context.getPortalObject()
ticket = context
authenticated_member = portal.portal_membership.getAuthenticatedMember()
person = authenticated_member.getUserValue()
person_relative_url = person.getRelativeUrl()

# Max ~3Mb
if int(REQUEST.getHeader('Content-Length', 0)) > 3145728:
  REQUEST.RESPONSE.setStatus(413)
  return ""

ticket_destination_relative_url = ticket.getDestination()
ticket_destination_value = portal.restrictedTraverse(ticket_destination_relative_url, None)

role_list = authenticated_member.getRolesInContext(ticket)
is_ticket_handler = ('Assignee' in role_list) or ('Assignor' in role_list)

if is_ticket_handler:
  # Check first is user is Assign* on ticket, as, with workgroup,
  # a user may be both Assign* and destination value
  direction = 'outgoing'
elif person_relative_url == ticket.getDestination():
  direction = 'incoming'
elif (ticket_destination_value is not None) and (len(portal.portal_catalog(
  portal_type='Assignment Request',
  simulation_state='validated',
  destination__uid=ticket_destination_value.getUid(),
  destination_decision__uid=person.getUid(),
  limit=1
)) == 1):
  # current person is member of ticket workgroup
  direction = 'incoming'
  # Keep workgroup as source, in order to allow
  # all workgroup members to see the event
  person_relative_url = ticket_destination_relative_url
else:
  direction = 'outgoing'

if resource is None:
  resource = ticket.getResource()

event = ticket.Ticket_createProjectEvent(
  title, direction, 'Web Message',
  resource,
  text_content=text_content,
  content_type='text/plain',
  attachment=attachment,
  source=person_relative_url
)

if ticket.getPortalType() == 'Support Request':
  try:
    ticket.validate()
  except (AttributeError, UnsupportedWorkflowMethod):
    pass

if batch:
  return event
return event.Base_redirect()
