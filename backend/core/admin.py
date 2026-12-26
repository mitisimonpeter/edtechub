from django.contrib import admin
from .models import BlogPost, ContactMessage, NewsletterSubscriber, SiteSetting
from .forms import BlogPostAdminForm


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'created_at')
    search_fields = ('email',)
    readonly_fields = ('created_at',)


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('key',)


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    form = BlogPostAdminForm
    list_display = ('title', 'author', 'category', 'status', 'published_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'excerpt', 'body', 'author')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'published_at'
    fieldsets = (
        (None, {'fields': ('title', 'slug', 'excerpt', 'body')}),
        ('Details', {'fields': ('author', 'category')}),
        ('Cover image', {'fields': ('cover_image', 'cover_image_alt', 'cover_image_url')}),
        ('Publishing', {'fields': ('status', 'published_at', 'created_at', 'updated_at')}),
    )
