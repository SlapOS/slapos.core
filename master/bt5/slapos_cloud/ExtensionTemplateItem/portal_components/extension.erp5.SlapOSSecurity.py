###############################################################################
#
# Copyright (c) 2012 Nexedi SA and Contributors. All Rights Reserved.
#
# WARNING: This program as such is intended to be used by professional
# programmers who take the whole responsibility of assessing all potential
# consequences resulting from its eventual inadequacies and bugs
# End users who are looking for a ready-to-use solution with commercial
# guarantees and support are strongly advised to contract a Free Software
# Service Company
#
# This program is Free Software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
##############################################################################

#from Products.ERP5Security.ERP5GroupManager import ConsistencyError
from AccessControl.SecurityManagement import getSecurityManager, \
             setSecurityManager, newSecurityManager
from AccessControl import Unauthorized


class ShadowUserContextManager(object):
  """
  Context manager for changing switch security context with a user shadow
  """
  def __init__(self, portal, user_document=None):
    self._user_document = user_document
    self._portal = portal.getPortalObject()
    self._security_manager = None

  def __enter__(self):
    if self._portal.portal_membership.isAnonymousUser():
      # Do not allow anonymous context switching
      raise Unauthorized("You must be logged in")

    if self._user_document is None:
      # Get current authenticated user
      self._user_document = self._portal.portal_membership.getAuthenticatedMember().getUserValue()

    if self._user_document is None:
      # No user found, do not change security context (for manager)
      return

    # Ensure current user has access to the document
    user_document_relative_url = self._user_document.getRelativeUrl()
    if self._user_document.getPortalType() not in ('Person', 'Software Instance', 'Compute Node'):
      raise Unauthorized("%s portal type %r is not supported" % (
        user_document_relative_url,
        self._user_document.getPortalType(),
      ))

    # Switch to the shadow user temporarily, so that the behavior would not
    # change even if this method is invoked by random users.
    acl_users = self._portal.acl_users
    user_id = self._user_document.getUserId()
    if user_id is None:
      raise Unauthorized('%r is not configured' % user_document_relative_url)
    real_user = acl_users.getUserById(user_id)
    if real_user is None:
      raise Unauthorized('%s is not loggable user' % user_document_relative_url)
    self._security_manager = getSecurityManager()
    shadow_user = acl_users.getUserById('SHADOW-' + user_id)
    if shadow_user is None:
      raise Unauthorized('Shadow of %s is not loggable user' % user_document_relative_url)
    newSecurityManager(None, shadow_user)

  def __exit__(self, *args, **kw):
    if self._security_manager is not None:
      # Restore the original user.
      setSecurityManager(self._security_manager)


def createShadowUserContextManager(self, user_document=None):
  return ShadowUserContextManager(self.getPortalObject(),
                                  user_document=user_document)


def restrictMethodAsShadowUser(self, shadow_document=None, callable_object=None,
                               argument_list=None, argument_dict=None):
  """
  Restrict the security access of a method to the unaccessible shadow user
  associated to the current user.

  Kept for compatibility. To be replaced by the context manager
  """
  if argument_list is None:
    argument_list = []
  if argument_dict is None:
    argument_dict = {}
  if shadow_document is None or callable_object is None:
    raise TypeError('shadow_document and callable_object cannot be None')

  with ShadowUserContextManager(self.getPortalObject(), user_document=shadow_document):
    return callable_object(*argument_list, **argument_dict)
