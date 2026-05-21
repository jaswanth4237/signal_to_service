from django.test import TestCase
from django.contrib.auth.models import User
from orders.models import Order, UserStats
from orders.services import create_order
from django.db.models.signals import post_save

class ServiceLayerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', 'test@example.com', 'password')

    def test_create_order_service(self):
        order = create_order(user=self.user, total=120.50)
        
        # Assert order created
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total, 120.50)
        
        # Assert stats updated
        stats = UserStats.objects.get(user=self.user)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, 120.50)

    def test_signal_is_disconnected(self):
        # Ensure that Order.objects.create directly does not update stats
        # proving the signal is disconnected
        Order.objects.create(user=self.user, total=50.0)
        with self.assertRaises(UserStats.DoesNotExist):
            UserStats.objects.get(user=self.user)
