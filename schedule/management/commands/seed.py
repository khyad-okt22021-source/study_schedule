from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group,Permission
from schedule.models import *
class Command(BaseCommand):
 help='Creates synthetic sample data and permission groups; no users or passwords.'
 def handle(self,*args,**kwargs):
  for name,perms in [('Учебная часть',['add_timetable','view_timetable','view_lesson','change_lesson']+[f'{a}_{m}' for m in ('teacher','studygroup','subject','room','slot','unavailable','plan') for a in ('add','change','delete','view')]),('Читатели',['view_timetable','view_lesson'])]:
   g,_=Group.objects.get_or_create(name=name);g.permissions.set(Permission.objects.filter(content_type__app_label='schedule',codename__in=perms))
  a,_=Teacher.objects.get_or_create(name='Преподаватель А');b,_=Teacher.objects.get_or_create(name='Преподаватель Б');g,_=StudyGroup.objects.get_or_create(name='Тест-01',defaults={'size':20});h,_=StudyGroup.objects.get_or_create(name='Тест-02',defaults={'size':15});s,_=Subject.objects.get_or_create(name='Программирование');q,_=Subject.objects.get_or_create(name='Базы данных')
  Room.objects.get_or_create(name='101',defaults={'capacity':30,'kind':'lecture'});Room.objects.get_or_create(name='202',defaults={'capacity':25,'kind':'lab'})
  for d in range(1,6):
   for o in range(1,5):Slot.objects.get_or_create(day=d,order=o)
  for t,grp,sub,kind,c in [(a,g,s,'lecture',2),(a,h,s,'lecture',2),(b,g,q,'lab',2),(b,h,q,'lab',2)]:Plan.objects.get_or_create(teacher=t,group=grp,subject=sub,kind=kind,defaults={'count':c})
  self.stdout.write('Демонстрационные данные подготовлены')
