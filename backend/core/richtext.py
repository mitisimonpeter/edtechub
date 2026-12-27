import bleach


def sanitize_body(value):
    return bleach.clean(
        value, tags={'p', 'br', 'h2', 'h3', 'strong', 'b', 'em', 'i', 'u', 's',
                     'blockquote', 'ol', 'ul', 'li', 'a', 'img'},
        attributes={'a': ['href', 'title'], 'img': ['src', 'alt', 'width', 'height']},
        protocols={'http', 'https', 'mailto'}, strip=True, strip_comments=True,
    )
