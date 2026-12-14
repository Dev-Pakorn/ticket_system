from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect

from events.models import Event
from .models import Order
from .forms import OrderForm


def create_order(request, event_id):
    if request.method == 'POST':
        with transaction.atomic():
            event = get_object_or_404(
                Event.objects.select_for_update(),
                pk=event_id
            )
            form = OrderForm(request.POST, event=event)
            if form.is_valid():
                order = form.save(commit=False)
                order.event = event
                order.save()

                event.available_tickets -= order.quantity
                event.save(update_fields=['available_tickets'])

                return redirect('order-success', order_id=order.id)
    else:
        event = get_object_or_404(Event, pk=event_id)
        form = OrderForm(event=event)

    return render(request, 'orders/order_form.html', {
        'form': form,
        'event': event,
    })


def order_success(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related('event'),
        pk=order_id
    )
    total_price = order.event.price * order.quantity
    return render(request, 'orders/order_success.html', {
        'order': order,
        'total_price': total_price,
    })