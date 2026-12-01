from django.db import models


class Flower(models.Model):
    CATEGORY_CHOICES = [
        ('pots', 'Fibreglass Flower Pots'),
        ('bouquets', 'Flower Bouquets'),
        ('plants', 'Potted & Hanging Plants'),
    ]

    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='pots')
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='products/')
    is_bestseller = models.BooleanField(default=False)
    is_seasonal = models.BooleanField(default=False)
    is_new = models.BooleanField(default=False)
    is_budget = models.BooleanField(default=False)

    def __str__(self):
        return self.name
