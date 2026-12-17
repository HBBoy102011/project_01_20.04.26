from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from .models import Comment, Product
from .views import home

User = get_user_model()


class ShopModelsTests(TestCase):
    def test_product_str(self):
        product = Product.objects.create(name="Кепка", description="Описание")
        self.assertEqual(str(product), "Кепка")

    def test_comment_str(self):
        product = Product.objects.create(name="Кепка", description="Описание")
        user = User.objects.create_user(username="tester", password="pass12345")
        comment = Comment.objects.create(product=product, author=user, text="Класс!")
        self.assertEqual(str(comment), f"{user} → {product}")

    def test_comments_sorted_newest_first(self):
        product = Product.objects.create(name="Кепка", description="Описание")
        user = User.objects.create_user(username="tester", password="pass12345")
        first = Comment.objects.create(product=product, author=user, text="Первый")
        second = Comment.objects.create(product=product, author=user, text="Второй")
        self.assertEqual(list(product.comments.all()), [second, first])


class ShopViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="pass12345")
        self.product = Product.objects.create(name="Кепка", description="Описание")

    def test_home_view_lists_products(self):
        request = RequestFactory().get("/")
        request.user = self.user
        response = home(request)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Кепка")

    def test_product_detail_page(self):
        response = self.client.get(reverse("shop:product_detail", args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Кепка")
        self.assertContains(response, "Комментарии (0)")

    def test_product_detail_missing_returns_404(self):
        response = self.client.get(reverse("shop:product_detail", args=[999999]))
        self.assertEqual(response.status_code, 404)

    def test_authenticated_user_adds_comment(self):
        self.client.force_login(self.user)
        url = reverse("shop:product_detail", args=[self.product.pk])
        response = self.client.post(url, {"text": "  Отличная вещь  "})
        self.assertRedirects(response, url)
        comment = Comment.objects.get()
        self.assertEqual(comment.text, "Отличная вещь")
        self.assertEqual(comment.author, self.user)

    def test_anonymous_post_does_not_add_comment(self):
        url = reverse("shop:product_detail", args=[self.product.pk])
        response = self.client.post(url, {"text": "Аноним"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Comment.objects.exists())
