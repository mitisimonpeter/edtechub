from django import forms
from django.urls import reverse


class BlogBodyWidget(forms.Textarea):
    template_name = 'core/widgets/blog_body.html'

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context['upload_url'] = reverse('admin:core_blogpost_upload_image')
        return context

    class Media:
        css = {'all': ('core/vendor/quill/quill.snow.css', 'core/blog-editor.css')}
        js = ('core/vendor/quill/quill.js', 'core/blog-editor.js')
