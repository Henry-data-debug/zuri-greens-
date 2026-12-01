from django.shortcuts import render, get_object_or_404
from flowers.models import Flower


def shop(request):
    flowers = Flower.objects.all()
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Shop All Products',
            'subtitle': 'Browse our complete Zuri Greens collection — handcrafted fibreglass flower pots, fresh gifting bouquets, and lush hanging plants.',
            'active_tab': 'shop',
        },
    )


def fibreglass_pots(request):
    flowers = Flower.objects.filter(category='pots')
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Fibreglass Flower Pots',
            'subtitle': 'Durable, weather-resistant fibreglass planters in sculpted, glossy, matte, and ombre finishes for homes, patios, and offices.',
            'active_tab': 'fibreglass_pots',
        },
    )


def flower_bouquets(request):
    flowers = Flower.objects.filter(category='bouquets')
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Flower Bouquets',
            'subtitle': 'Fresh hand-tied gifting bouquets crafted daily with Kenyan roses, tulips, lilies, orchids, and sunflowers.',
            'active_tab': 'flower_bouquets',
        },
    )


def potted_plants(request):
    flowers = Flower.objects.filter(category='plants')
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Potted & Hanging Plants',
            'subtitle': 'Vibrant flowering baskets, trailing succulents, and lush ferns ready to brighten your veranda or indoor space.',
            'active_tab': 'potted_plants',
        },
    )


def search_flowers(request):
    query = request.GET.get('q', '').strip()
    results = Flower.objects.filter(name__icontains=query) if query else Flower.objects.none()
    return render(request, 'flowers/search_results.html', {'results': results, 'query': query})


def flower_detail(request, id):
    flower = get_object_or_404(Flower, id=id)
    description_lines = [line.strip() for line in flower.description.splitlines() if line.strip()]
    related_flowers = Flower.objects.filter(category=flower.category).exclude(id=flower.id)[:4]
    if not related_flowers:
        related_flowers = Flower.objects.exclude(id=flower.id)[:4]
    return render(
        request,
        'flowers/detail.html',
        {
            'flower': flower,
            'description_lines': description_lines,
            'related_flowers': related_flowers,
        },
    )


def bestsellers(request):
    flowers = Flower.objects.filter(is_bestseller=True)
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Bestsellers',
            'subtitle': 'Our most-loved fibreglass planters, bouquets, and greenery chosen by customers across Nairobi.',
            'active_tab': 'bestsellers',
        },
    )


def seasonal(request):
    flowers = Flower.objects.filter(is_seasonal=True)
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'Seasonal Picks',
            'subtitle': 'Fresh blooms and seasonal statement planters curated for right now.',
            'active_tab': 'seasonal',
        },
    )


def new_flowers(request):
    flowers = Flower.objects.filter(is_new=True)
    return render(
        request,
        'flowers/list.html',
        {
            'flowers': flowers,
            'title': 'New Arrivals',
            'subtitle': 'Just landed in our Nairobi studio — explore our newest fibreglass pots, bouquets, and hanging plants.',
            'active_tab': 'new_flowers',
        },
    )
