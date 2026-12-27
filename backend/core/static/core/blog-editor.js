document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.blog-body-widget').forEach((widget) => {
    const source = widget.querySelector('textarea');
    const form = source.closest('form');
    const format = form.querySelector('[name="body_format"]');
    const status = widget.querySelector('.blog-editor-status');
    if (!window.Quill || !format) return;
    let pending = false;
    const quill = new Quill(widget.querySelector('.blog-visual-editor'), {
      theme: 'snow',
      placeholder: 'Write your article here…',
      formats: ['header', 'bold', 'italic', 'underline', 'strike', 'list', 'blockquote', 'link', 'image'],
      modules: { toolbar: [[{ header: [2, 3, false] }], ['bold', 'italic', 'underline'],
        [{ list: 'ordered' }, { list: 'bullet' }], ['blockquote', 'link', 'image'], ['clean']] }
    });
    if (format.value === 'html') quill.clipboard.dangerouslyPasteHTML(source.value);
    else quill.setText(source.value);
    widget.classList.add('is-ready');
    source.required = false;
    const upload = async (file) => {
      if (!file || pending) return;
      if (file.size > 5 * 1024 * 1024) {
        status.textContent = 'Choose an image smaller than 5 MB.';
        return;
      }
      const selection = quill.getSelection(true) || { index: quill.getLength() - 1 };
      const alt = window.prompt('Describe this image for readers using screen readers:', '');
      if (alt === null) return;
      pending = true;
      status.textContent = 'Uploading image… Please wait before saving.';
      try {
        const data = new FormData();
        data.append('image', file);
        const response = await fetch(widget.dataset.uploadUrl, {
          method: 'POST', credentials: 'same-origin', body: data,
          headers: { 'X-CSRFToken': form.querySelector('[name="csrfmiddlewaretoken"]').value }
        });
        if (response.redirected) throw new Error('Your session expired. Sign in again before uploading.');
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'The image could not be uploaded.');
        quill.insertEmbed(selection.index, 'image', result.url, 'user');
        const image = Array.from(quill.root.querySelectorAll('img')).find(node => node.getAttribute('src') === result.url);
        if (image) image.setAttribute('alt', alt);
        quill.update('silent');
        quill.setSelection(selection.index + 1, 0, 'silent');
        status.textContent = 'Image inserted. Save the post to keep your changes.';
      } catch (error) {
        status.textContent = error.message || 'Upload failed. Try again.';
      } finally {
        pending = false;
      }
    };
    quill.getModule('toolbar').addHandler('image', () => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = 'image/jpeg,image/png,image/webp';
      input.addEventListener('change', () => upload(input.files[0]), { once: true });
      input.click();
    });
    quill.root.addEventListener('paste', (event) => {
      const image = Array.from(event.clipboardData.files).find(file => file.type.startsWith('image/'));
      if (image) { event.preventDefault(); event.stopPropagation(); upload(image); }
    }, true);
    form.addEventListener('submit', (event) => {
      if (pending) {
        event.preventDefault();
        status.textContent = 'Wait for the image upload to finish before saving.';
        return;
      }
      source.value = quill.getSemanticHTML();
      format.value = 'html';
    });
  });
});
