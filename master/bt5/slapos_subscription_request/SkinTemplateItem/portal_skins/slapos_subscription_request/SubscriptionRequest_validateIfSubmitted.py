from zExceptions import Unauthorized
if REQUEST is not None:
  raise Unauthorized

subscription_request = context
portal = context.getPortalObject()
assert subscription_request.getPortalType() == 'Subscription Request'
assert subscription_request.getSimulationState() == 'submitted'

subscription_request.reindexObject(activate_kw=activate_kw)

def markHistory(document, comment):
  portal_workflow = document.portal_workflow
  last_workflow_item = portal_workflow.getInfoFor(ob=document,
                                          name='comment', wf_id='edit_workflow')
  if last_workflow_item != comment:
    subscription_request.Ticket_createProjectEvent(
      "Can not activate your new service: %s" % subscription_request.getAggregateTitle(),
      'outgoing', 'Web Message',
      portal.service_module.slapos_crm_information.getRelativeUrl(),
      text_content=comment,
      content_type='text/plain'
    )
    portal_workflow.doActionFor(document, action='edit_action', comment=comment)

item = subscription_request.getAggregateValue()
if item is None:
  resource = subscription_request.getResourceValue()
  raise ValueError('Unsupported resource: %s' % resource.getRelativeUrl())

if item.getValidationState() in ['invalidated', 'archived']:
  return subscription_request.cancel(
    comment="%s is %s." % (item.getPortalType(), item.getValidationState()))


# If the virtual master is not in the expected subscription status,
# do not accept any new service (compute node, instance) for it
if (((subscription_request.getSourceProjectValue() is not None) and
     (subscription_request.getSourceProjectValue().Item_getSubscriptionStatus() != 'subscribed')) or
    ((subscription_request.getDestinationProjectValue() is not None) and
     (subscription_request.getDestinationProjectValue().Item_getSubscriptionStatus() != 'subscribed'))):
  return markHistory(subscription_request,
                     'Virtual master subscription is not valid.')

is_deposit_check_needed = subscription_request.isDepositCheckNeeded()

subscription_change_request = subscription_request.getCausalityValue(portal_type='Subscription Change Request')
if subscription_change_request is not None:
  previous_open_sale_order = subscription_change_request.getCausalityValue(portal_type='Open Sale Order')
  if previous_open_sale_order is not None:
    # If the Subscription Request comes from a previously validated Open Sale Order,
    # do NOT check the deposit.
    # The new Subscription Request may change the buyer, who may not have enough credits
    # (deposit is PER buyer)
    # BUT, we do not want to block the working service in such case
    # (somebody already paid a deposit the first time)
    # If the buyer was changed, consider the system Sale Agents trust the new buyer
    is_deposit_check_needed = False

if is_deposit_check_needed:
  # Accept the subscription only if user paid the security payment
  total_price = subscription_request.getTotalPrice()
  if 0 < total_price:

    customer = subscription_request.getDestinationSectionValue()
    if customer.getPortalType() not in portal.getPortalEntityTypeList():
      raise ValueError(
        '%s is cannot handle deposit or invoices payments.' % customer.getPortalType())

    balance = customer.Entity_getDepositBalanceAmount([subscription_request])

    # XXX what is the guarantee deposit account_type?
    if balance < total_price:
      markHistory(subscription_request,
                  'Your user does not have enough deposit.')
      return

if subscription_request.checkConsistency():
  return markHistory(subscription_request,
    str(subscription_request.checkConsistency()[0].getTranslatedMessage()))

subscription_request.SubscriptionRequest_createOpenSaleOrder()
subscription_request.validate()
subscription_request.invalidate()
