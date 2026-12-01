from django.contrib.auth import get_user_model
from orders.models import CartItem


def cart_summary(request):
    count = 0
    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
        count = sum(item.quantity for item in items)
    elif request.session.session_key:
        username = f"guest_{request.session.session_key[:24]}"
        User = get_user_model()
        user = User.objects.filter(username=username).first()
        if user:
            items = CartItem.objects.filter(user=user)
            count = sum(item.quantity for item in items)
    return {'cart_count': count}
