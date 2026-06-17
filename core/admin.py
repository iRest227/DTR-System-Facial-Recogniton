from django.contrib import admin

from .models import (
    AuditLog,
    AttendanceLog,
    BusinessProfile,
    DTRReportLog,
    DeviceStation,
    Employee,
    FaceProfile,
    FailedAttempt,
    UserAccount,
)


admin.site.register(BusinessProfile)
admin.site.register(Employee)
admin.site.register(UserAccount)
admin.site.register(FaceProfile)
admin.site.register(DeviceStation)
admin.site.register(AttendanceLog)
admin.site.register(FailedAttempt)
admin.site.register(DTRReportLog)
admin.site.register(AuditLog)

# Register your models here.
