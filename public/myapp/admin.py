
from django.contrib import admin
from myapp import models
from .models import *

admin.site.register(RescueTeam)
admin.site.register(EmergencyCategory)
admin.site.register(EmergencyReport)
admin.site.register(RescueOperation)
admin.site.register(SafetyGuideline)
admin.site.register(Notification)
admin.site.register(Login)
admin.site.register(District)
admin.site.register(Citizen)
admin.site.register(RescueCenter)

