from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import CarForm, MoveForm
from .models import Car, OrderingService

PAGE_SIZE = 200

def car_list(request):
    color = request.GET.get("color")
    cars = Car.objects.all()
    if color:
        cars = cars.filter(color=color)
    cars = cars.order_by("sort_key", "id")[:PAGE_SIZE]
    colors = Car.objects.order_by().values_list("color", flat=True).distinct()
    form = CarForm()
    return render(request, "cars/list.html", {"cars": cars, "colors": colors, "selected_color": color, "form": form})

@require_POST
def car_create(request):
    form = CarForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest(form.errors.as_json())
    car = form.save(commit=False)
    car.sort_key = OrderingService.next_sort_key()
    car.save()
    return HttpResponseRedirect(reverse("car_list"))

@require_POST
def car_delete(request, pk: int):
    car = get_object_or_404(Car, pk=pk)
    car.delete()
    return HttpResponseRedirect(reverse("car_list"))

@require_POST
def car_move_before(request, pk: int):
    car = get_object_or_404(Car, pk=pk)
    form = MoveForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    target_id = form.cleaned_data.get("target_id")
    target = get_object_or_404(Car, pk=target_id) if target_id else None
    OrderingService.move_before(car, target)
    return JsonResponse({"ok": True})

@require_POST
def car_move_after(request, pk: int):
    car = get_object_or_404(Car, pk=pk)
    form = MoveForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    target_id = form.cleaned_data.get("target_id")
    target = get_object_or_404(Car, pk=target_id) if target_id else None
    OrderingService.move_after(car, target)
    return JsonResponse({"ok": True})