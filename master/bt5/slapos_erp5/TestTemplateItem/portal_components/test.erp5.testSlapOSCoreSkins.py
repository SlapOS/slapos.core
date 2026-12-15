# -*- coding: utf-8 -*-
##############################################################################
#
# Copyright (C) 2023  Nexedi SA and Contributors.
#
# This program is free software: you can Use, Study, Modify and Redistribute
# it under the terms of the GNU General Public License version 3, or (at your
# option) any later version, as published by the Free Software Foundation.
#
# You can also Link and Combine this program with other software covered by
# the terms of any of the Free Software licenses or any of the Open Source
# Initiative approved licenses and Convey the resulting work. Corresponding
# source of such a combination shall include the source code for all other
# software used.
#
# This program is distributed WITHOUT ANY WARRANTY; without even the implied
# warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# See COPYING file for full licensing terms.
# See https://www.nexedi.com/licensing for rationale and options.
#
##############################################################################
from erp5.component.test.SlapOSTestCaseMixin import SlapOSTestCaseMixin
from AccessControl import getSecurityManager

class TestSlapOSCoreMixin(SlapOSTestCaseMixin):

  def afterSetUp(self):
    SlapOSTestCaseMixin.afterSetUp(self)
    self.user_id = getSecurityManager().getUser().getId()

  def createPerson(self):
    return self.portal.person_module.newContent(portal_type="Person")

  def createWorkgroup(self):
    return self.portal.workgroup_module.newContent(portal_type="Workgroup")

  def createOrganisation(self):
    return self.portal.organisation_module.newContent(portal_type="Organisation")

class TestPerson_getSecurityCategoryFromSelfShadow(TestSlapOSCoreMixin):
  def test(self):
    doc = self.createPerson()

    self.assertEqual([],
      self.portal.Person_getSecurityCategoryFromSelfShadow([], None, None, None))

    self.assertEqual({'Auditor': ['SHADOW-%s' % (doc.getUserId())]},
      self.portal.Person_getSecurityCategoryFromSelfShadow([], None, doc, None)) 

class TestERP5Type_getSecurityCategoryFromParent(TestSlapOSCoreMixin):
  def test(self):
    doc = self.createPerson()
    sub_doc = doc.newContent(portal_type="ERP5 Login")

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParent([], None, None, None))

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParent([], None, sub_doc, None)) 

    self.assertEqual([{'group': doc.getRelativeUrl()}],
      self.portal.ERP5Type_getSecurityCategoryFromParent(["group"], None, sub_doc, None)) 

    self.assertEqual([{'group': doc.getRelativeUrl()}, {'couscous': doc.getRelativeUrl()}],
      self.portal.ERP5Type_getSecurityCategoryFromParent(["group", "couscous"], None, sub_doc, None)) 

class TestERP5Type_getSecurityCategoryFromParentContent(TestSlapOSCoreMixin):
  def test(self):
    doc = self.createPerson()
    org = self.createOrganisation()
    doc.edit(subordination=org.getRelativeUrl())
    sub_doc = doc.newContent(portal_type="ERP5 Login")

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParentContent([], None, None, None))

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParentContent([], None, sub_doc, None)) 

    self.assertEqual([{'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromParentContent(["subordination"], None, sub_doc, None)) 

    self.assertEqual([{'group': []}, {'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromParentContent(["group", "subordination"], None, sub_doc, None)) 

class TestERP5Type_getSecurityCategoryFromContentParent(TestSlapOSCoreMixin):
  def test(self):
    doc = self.createPerson()
    org = self.createOrganisation()
    sub_org_document = org.newContent(portal_type="Address")
    doc.edit(subordination=sub_org_document.getRelativeUrl())

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromContentParent([], None, None, None))

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromContentParent([], None, doc, None)) 

    self.assertEqual([{'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromContentParent(["subordination"], None, doc, None)) 

    self.assertEqual([{'group': []}, {'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromContentParent(["group", "subordination"], None, doc, None)) 

class TestERP5Type_getSecurityCategoryFromParentContentParent(TestSlapOSCoreMixin):
  def test(self):
    doc = self.createPerson()
    sub_doc = doc.newContent(portal_type="ERP5 Login")
    org = self.createOrganisation()
    sub_org_document = org.newContent(portal_type="Address")
    doc.edit(subordination=sub_org_document.getRelativeUrl())

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParentContentParent([], None, None, None))

    self.assertEqual([],
      self.portal.ERP5Type_getSecurityCategoryFromParentContentParent([], None, doc, None)) 

    self.assertEqual([{'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromParentContentParent(["subordination"], None, sub_doc, None)) 

    self.assertEqual([{'group': []}, {'subordination': [org.getRelativeUrl()]}],
      self.portal.ERP5Type_getSecurityCategoryFromParentContentParent(["group", "subordination"], None, sub_doc, None)) 


class TestSoftwareInstance_getSecurityCategoryFromUser(TestSlapOSCoreMixin):
  def _test(self, actor):
    instance_tree = self.portal.instance_tree_module.newContent(
      portal_type='Instance Tree',
      destination_section=actor.getRelativeUrl())

    instance = self.portal.software_instance_module.newContent(
      portal_type='Software Instance',
      specialise=instance_tree.getRelativeUrl())

    self.assertEqual([],
      self.portal.SoftwareInstance_getSecurityCategoryFromUser([], None, None, None))

    self.assertEqual([],
      self.portal.SoftwareInstance_getSecurityCategoryFromUser([], None, instance, None)) 

    self.assertEqual([{'destination_section': [actor.getRelativeUrl()]}],
      self.portal.SoftwareInstance_getSecurityCategoryFromUser(["destination_section"], None, instance, None)) 

    self.assertEqual([{'couscous': [actor.getRelativeUrl()]}, {'destination_section': [actor.getRelativeUrl()]}],
      self.portal.SoftwareInstance_getSecurityCategoryFromUser(["couscous", "destination_section"], None, instance, None)) 

  def test_SoftwareInstance_getSecurityCategoryFromUser_person(self):
    return self._test(self.createPerson())

  def test_SoftwareInstance_getSecurityCategoryFromUser_workgroup(self):
    return self._test(self.createWorkgroup())


class TestSlaveInstance_getSecurityCategoryFromSoftwareInstance(TestSlapOSCoreMixin):
  def test(self):
    computer_node = self.portal.compute_node_module.newContent(
      portal_type='Compute Node',
    )

    partition = computer_node.newContent(portal_type="Compute Partition")

    instance = self.portal.software_instance_module.newContent(
      portal_type='Software Instance',
      aggregate=partition.getRelativeUrl())

    instance.validate()
    slave_instance = self.portal.software_instance_module.newContent(
      portal_type='Slave Instance',
      aggregate=partition.getRelativeUrl())

    self.tic()  # Script calls catalog so it requires indexation

    self.assertEqual([],
      self.portal.SlaveInstance_getSecurityCategoryFromSoftwareInstance([], None, None, None))

    self.assertEqual([],
      self.portal.SlaveInstance_getSecurityCategoryFromSoftwareInstance([], None, slave_instance, None)) 

    self.assertEqual([{'aggregate': [instance.getRelativeUrl()]}],
      self.portal.SlaveInstance_getSecurityCategoryFromSoftwareInstance(["aggregate"], None, slave_instance, None)) 

    self.assertEqual([{'couscous': [instance.getRelativeUrl()]}, {'aggregate': [instance.getRelativeUrl()]}],
      self.portal.SlaveInstance_getSecurityCategoryFromSoftwareInstance(["couscous", "aggregate"], None, slave_instance, None)) 


class TestBase_getSecurityCategoryAsShadowUser(TestSlapOSCoreMixin):
  def _test_destination_section(self, actor):
    event = self.portal.system_event_module.newContent(
      portal_type='Payzen Event', destination_section_value=actor)

    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser([], None, None, None))

    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser([], None, event, None)) 

    shadow_user_id = 'SHADOW-%s' % actor.getUserId()
    self.assertEqual({'Assignee': [shadow_user_id], 'Auditor': [shadow_user_id]},
      self.portal.Base_getSecurityCategoryAsShadowUser(["destination_section"], None, event, None)) 

    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser(["couscous", "destination_section"], None, event, None))

  def test_getSecurityCategoryAsShadowUser_personDestinationSection(self):
    return self._test_destination_section(self.createPerson())

  def test_getSecurityCategoryAsShadowUser_workgroupDestinationSection(self):
    return self._test_destination_section(self.createWorkgroup())

  def _test_destination(self, actor):
    payment = self.portal.accounting_module.newContent(
      portal_type='Payment Transaction', destination_value=actor)

    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser([], None, None, None))

    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser(["destination_section"], None, payment, None)) 

    shadow_user_id = 'SHADOW-%s' % actor.getUserId()
    self.assertEqual({'Assignee': [shadow_user_id], 'Auditor': [shadow_user_id]},
      self.portal.Base_getSecurityCategoryAsShadowUser(["destination"], None, payment, None)) 

    # It only consider the first one.
    self.assertEqual([],
      self.portal.Base_getSecurityCategoryAsShadowUser(["couscous", "destination"], None, payment, None)) 

  def test_getSecurityCategoryAsShadowUser_personDestination(self):
    return self._test_destination(self.createPerson())

  def test_getSecurityCategoryAsShadowUser_workgroupDestination(self):
    return self._test_destination(self.createWorkgroup())


class TestBase_hasValidProject(TestSlapOSCoreMixin):
  def test(self):
    project = self.addProject()
    support_request = self.portal.support_request_module.newContent(
      portal_type='Support Request',
      destination_project_value=project)

    self.assertTrue(
      support_request.Base_hasValidProject('destination_project'))
    self.assertFalse(
      support_request.Base_hasValidProject('source_project'))

    project.invalidate()

    self.assertFalse(
      support_request.Base_hasValidProject('destination_project'))
