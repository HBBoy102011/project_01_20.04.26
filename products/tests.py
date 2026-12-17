from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Product


class ProductModelTests(TestCase):
    def test_str_and_defaults(self):
        product = Product.objects.create(name="Часы", description="Описание", price=Decimal("1990.00"))
        self.assertEqual(str(product), "Часы")
        self.assertTrue(product.available)


class ProductViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.available = [
            Product.objects.create(name=f"Товар {i}", description="Описание", price=Decimal("100.00"))
            for i in range(1, 6)
        ]
        cls.hidden = Product.objects.create(
            name="Скрытый", description="Нет в продаже", price=Decimal("50.00"), available=False
        )

    def test_product_list_shows_only_available_on_first_page(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 4)
        self.assertContains(response, "Каталог товаров")
        self.assertNotContains(response, "Скрытый")

    def test_product_list_second_page(self):
        response = self.client.get(reverse("product_list"), {"page": 2})
        self.assertEqual(len(response.context["page_obj"]), 1)
        self.assertContains(response, "Товар 5")

    def test_add_to_cart_and_cart_page(self):
        product = self.available[0]
        response = self.client.get(reverse("add_to_cart", args=[product.pk]))
        self.assertRedirects(response, reverse("product_list"))
        cart = self.client.session.get("cart")
        self.assertIn(str(product.pk), cart)
        self.assertEqual(cart[str(product.pk)]["quantity"], 1)
        page = self.client.get(reverse("cart_detail"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Корзина товаров")
        self.assertContains(page, product.name)

    def test_remove_from_cart(self):
        product = self.available[0]
        self.client.get(reverse("add_to_cart", args=[product.pk]))
        response = self.client.get(reverse("remove_from_cart", args=[product.pk]))
        self.assertRedirects(response, reverse("cart_detail"))
        self.assertEqual(self.client.session.get("cart"), {})

    def test_empty_cart_page(self):
        response = self.client.get(reverse("cart_detail"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ваша корзина пуста.")
