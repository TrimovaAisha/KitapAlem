from .models import Exchange

def nav_counts(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "pending_inbox_count": Exchange.objects.filter(to_user=request.user, status="pending").count()
    }
