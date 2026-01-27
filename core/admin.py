from django.contrib import admin
from .models import TeamMember

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'position', 'email', 'is_active', 'order')
    list_filter = ('is_active', 'position')
    search_fields = ('name', 'position', 'bio')
    list_editable = ('is_active', 'order')
    prepopulated_fields = {}
    ordering = ('order', 'name')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'position', 'bio', 'is_active', 'order')
        }),
        ('Contact Information', {
            'fields': ('email', 'linkedin', 'twitter')
        }),
        ('Media', {
            'fields': ('image',)
        }),
    )
