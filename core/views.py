from django.shortcuts import render
from flowers.models import Flower


def home(request):
    flowers = Flower.objects.all()
    pots = Flower.objects.filter(category='pots')
    bouquets = Flower.objects.filter(category='bouquets')
    plants = Flower.objects.filter(category='plants')

    # Curated 3-photo hero mosaic: 1 signature pot, 1 fresh bouquet, 1 lush hanging plant / statement pot
    hero_flowers = []
    for qs in (bouquets.filter(is_bestseller=True), pots.filter(is_bestseller=True), plants.filter(is_bestseller=True)):
        item = qs.first()
        if item and item not in hero_flowers:
            hero_flowers.append(item)
    if len(hero_flowers) < 3:
        for item in flowers:
            if item not in hero_flowers:
                hero_flowers.append(item)
            if len(hero_flowers) == 3:
                break

    # Featured selection on Home: balanced showcase across pots, bouquets, and plants
    featured_flowers = list(pots[:6]) + list(bouquets[:4]) + list(plants[:4])
    if not featured_flowers:
        featured_flowers = list(flowers[:12])

    min_price = flowers.order_by('price').values_list('price', flat=True).first()

    context = {
        'flowers': featured_flowers,
        'hero_flowers': hero_flowers,
        'pots_preview': pots.first(),
        'bouquets_preview': bouquets.first(),
        'plants_preview': plants.first(),
        'pots_count': pots.count(),
        'bouquets_count': bouquets.count(),
        'plants_count': plants.count(),
        'total_count': flowers.count(),
        'min_price': min_price,
    }
    return render(request, 'core/home.html', context)


def about_view(request):
    return render(request, 'core/about.html')


def contact_view(request):
    return render(request, 'core/contact.html')


def contact_form(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        return render(
            request,
            'core/contact.html',
            {'submitted': True, 'sender_name': name},
        )
    return render(request, 'core/contact.html')
