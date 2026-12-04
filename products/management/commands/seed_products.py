from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection

from orders.models import ShippingCompany
from products.models import Category, Product

CATEGORIES = {
    'beans': 'Whole beans',
    'tools': 'Coffee tools',
    'mugs': 'Coffee mugs',
}

# (id, category, name, price, image, description)
# The id MUST match data-product-id on the "Add to cart" button in shop.html.
PRODUCTS = [
    (1, 'beans', 'Maned Wolf Highland Roast', 68, 'c4.jpg', 'Peru · Medium roast · 250 g. Natural · fig, milk chocolate, peanut'),
    (2, 'beans', 'Blue Finch', 62, 'c1.jpg', 'Kenya · Medium-light roast · 220 g. Washed · blackcurrant, orange, black tea'),
    (3, 'beans', 'Toucan Rich Brew', 72, 'c6.jpg', 'Peru · Dark roast · 255 g. Organic · dark chocolate, red wine, almond'),
    (4, 'beans', 'Parrot Nectar', 58, 'c2.jpg', 'El Salvador · Medium roast · 230 g. Honey process · peach, milk cocoa, malt'),
    (5, 'beans', 'Skink Sun Bean', 64, 'c5.jpg', 'Ecuador · Dark roast · 240 g. Black natural · blueberry, date, cocoa'),
    (6, 'beans', 'Nutty Squirrel', 95, 'c7.jpg', 'Guatemala · Medium roast · 256 g. Antigua · hazelnut, cocoa, brown sugar'),
    (7, 'tools', 'Digital Coffee Scale', 85, 'scaler.jpg', 'Brushed steel · Walnut frame. Built-in timer and tare for repeatable brews'),
    (8, 'tools', 'Portable Grinder', 160, 'grinder.jpg', 'Steel and walnut · Digital display. Compact body that fits in a bag or on a shelf'),
    (9, 'tools', 'Coffee Tool Kit', 210, 'toolSet.jpg', 'Green leather case · Complete set. Grinder, dripper, kettle and server in one case'),
    (10, 'mugs', 'Forest Green Tumbler', 45, 'green.jpg', 'Tumbler · Straw lid. Coffee cherry and leaf print with a gold-tone lid'),
    (11, 'mugs', 'Blossom Travel Cup', 55, 'white.jpg', 'Travel cup · Sip lid. Cream finish with a blossom and cherry print'),
    (12, 'mugs', 'Burgundy Tumbler', 95, 'red.jpg', 'Tumbler · Straw lid. Matte burgundy finish with a gold tree logo'),
]


class Command(BaseCommand):
    help = 'Create the shop products (ids 1-12) and a default shipping company if they are missing.'

    def handle(self, *args, **options):
        cats = {}
        for slug, name in CATEGORIES.items():
            cats[slug], _ = Category.objects.get_or_create(slug=slug, defaults={'name': name})

        created = 0
        for pid, slug, name, price, image, desc in PRODUCTS:
            _, was_created = Product.objects.get_or_create(
                id=pid,
                defaults={
                    'name': name,
                    'description': desc,
                    'price': price,
                    'image_name': image,
                    'stock': 100,
                    'category': cats[slug],
                },
            )
            created += int(was_created)

        # Postgres: move the id counter past the ids we set by hand (no-op on SQLite)
        with connection.cursor() as cursor:
            for stmt in connection.ops.sequence_reset_sql(no_style(), [Product]):
                cursor.execute(stmt)

        # checkout needs at least one shipping company (edit prices later in /admin/)
        if not ShippingCompany.objects.exists():
            ShippingCompany.objects.create(name='Standard Shipping', price=15, delivery_days=3)
            ShippingCompany.objects.create(name='Express Shipping', price=30, delivery_days=1)

        self.stdout.write(self.style.SUCCESS(f'Products created: {created}. Total products: {Product.objects.count()}'))
