from django import template

register = template.Library()

@register.filter
def has_group(user, group_name):
    return user.is_authenticated and user.groups.filter(name=group_name).exists()

@register.filter
def stars(value):
    return '★' * value + '☆' * (5 - value)

@register.filter
def duration(event):
    delta = event.ends_at - event.starts_at
    total_minutes = int(delta.total_seconds() // 60)

    hours = total_minutes // 60
    minutes = total_minutes % 60

    if hours and minutes:
        return f'{hours}h {minutes}min'
    elif hours:
        return f'{hours}h'
    else:
        return f'{minutes}min'

@register.simple_tag(takes_context=True)
def url_replace(context, **kwargs):
    query = context['request'].GET.copy()
    for key, value in kwargs.items():
        query[key] = value

    return query.urlencode()