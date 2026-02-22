from django.contrib import admin
from core.models import University, Opportunity, ScrapeLog


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display  = ('name', 'website_url', 'last_checked', 'content_hash')
    search_fields = ('name',)
    readonly_fields = ('content_hash', 'last_checked')


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display   = ('title', 'university', 'category', 'is_new', 'scraped_at')
    list_filter    = ('university', 'category', 'is_new')
    search_fields  = ('title', 'description')
    readonly_fields = ('scraped_at',)
    list_per_page  = 25


@admin.register(ScrapeLog)
class ScrapeLogAdmin(admin.ModelAdmin):
    list_display  = ('university', 'status', 'timestamp', 'message')
    list_filter   = ('status', 'university')
    readonly_fields = ('timestamp',)
