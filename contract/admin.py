from django.contrib import admin
from .models import *

admin.site.register(Tenant)
@admin.register(ContractModel)
class ContractAdmin(admin.ModelAdmin):
    exclude = ('current_rent_payed',)
    readonly_fields = ('rent_paid',)
admin.site.register(PayedModel)