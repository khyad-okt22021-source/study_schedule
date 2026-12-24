from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.db import IntegrityError,transaction
from .models import *
from .services import generate,move
from .solver import SchedulingError
class IntegrationTests(TestCase):
 @classmethod
 def setUpTestData(cls):
  call_command('seed');cls.t=generate('Тестовый период')
  cls.viewer=get_user_model().objects.create_user('viewer',password='local-test-only');cls.viewer.user_permissions.add(Permission.objects.get(content_type__app_label='schedule',codename='view_timetable'))
 def test_full_load(self):self.assertEqual(self.t.lesson_set.count(),8)
 def test_no_duplicate_resources(self):
  rows=list(self.t.lesson_set.all())
  for f in ('teacher_id','group_id','room_id'):self.assertEqual(len({(x.slot_id,getattr(x,f)) for x in rows}),len(rows))
 def test_move_bad_room(self):
  l=self.t.lesson_set.first();r=Room.objects.create(name='Small',capacity=1,kind=l.plan.kind)
  with self.assertRaises(SchedulingError):move(l.pk,l.slot_id,r.pk)
 def test_anonymous(self):self.assertEqual(self.client.get('/').status_code,302)
 def test_view_and_export(self):
  self.client.force_login(self.viewer);self.assertEqual(self.client.get(f'/timetable/{self.t.pk}/').status_code,200);self.assertEqual(self.client.get(f'/timetable/{self.t.pk}/export/').status_code,200)
 def test_permissions(self):
  self.client.force_login(self.viewer);self.assertEqual(self.client.post('/generate/',{'name':'x'}).status_code,403)
 def test_database_constraint(self):
  l=self.t.lesson_set.first()
  with self.assertRaises(IntegrityError):
   with transaction.atomic():Lesson.objects.create(timetable=l.timetable,plan=l.plan,teacher=l.teacher,group=l.group,slot=l.slot,room=l.room)
