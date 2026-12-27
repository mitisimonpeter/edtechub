from django.contrib import admin
from .models import BlogPost, ContactMessage, NewsletterSubscriber, SiteSetting
from .forms import BlogPostAdminForm, InlineImageUploadForm
from django.core.files.storage import default_storage
from django.http import JsonResponse
from django.urls import path
from django.views.decorators.http import require_POST
from .uploads import blog_image_path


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
        (None, {'fields': ('title', 'slug', 'excerpt', 'body', 'body_format')}),
        ('Details', {'fields': ('author', 'category')}),
        ('Cover image', {'fields': ('cover_image', 'cover_image_alt', 'cover_image_url')}),
        ('Publishing', {'fields': ('status', 'published_at', 'created_at', 'updated_at')}),
    )

    def get_urls(self):
        return [path('upload-image/', self.admin_site.admin_view(require_POST(self.upload_image)),
                     name='core_blogpost_upload_image')] + super().get_urls()

    def upload_image(self, request):
        if not (self.has_add_permission(request) or self.has_change_permission(request)):
            return JsonResponse({'error': 'You do not have permission to upload blog images.'}, status=403)
        form = InlineImageUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            return JsonResponse({'error': ' '.join(str(error) for errors in form.errors.values() for error in errors)}, status=400)
        image = form.cleaned_data['image']
        name = default_storage.save(blog_image_path(None, image.name), image)
        return JsonResponse({'url': default_storage.url(name)})
