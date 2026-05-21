from django.test import TestCase
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from orders.models import Order, UserStats
from orders.signals import update_user_stats_on_order_save

class SignalTests(TestCase):
    def setUp(self):
        # We manually connect the signal because it was removed from apps.py during Phase 3
        post_save.connect(update_user_stats_on_order_save, sender=Order)
        
        self.user1 = User.objects.create_user('user1', 'user1@example.com', 'password')
        self.user2 = User.objects.create_user('user2', 'user2@example.com', 'password')

    def tearDown(self):
        # Explicitly disconnecting the signal to ensure test isolation
        post_save.disconnect(receiver=update_user_stats_on_order_save, sender=Order)

    def test_signal_updates_stats(self):
        order = Order.objects.create(user=self.user1, total=100.0)
        stats = UserStats.objects.get(user=self.user1)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, 100.0)

    def test_bulk_update_bypasses_signal(self):
        # Create initial orders for user1 to trigger signal normally
        Order.objects.create(user=self.user1, total=50.0)
        Order.objects.create(user=self.user1, total=150.0)
        
        stats_before = UserStats.objects.get(user=self.user1)
        self.assertEqual(stats_before.order_count, 2)
        self.assertEqual(stats_before.total_spent, 200.0)
        
        # Create orders for user2 directly using bulk_create (bypasses signal)
        orders = [
            Order(user=self.user2, total=25.0),
            Order(user=self.user2, total=75.0),
        ]
        Order.objects.bulk_create(orders)
        
        # Bulk update - change user2's orders to belong to user1
        # This bypasses the signal
        Order.objects.filter(user=self.user2).update(user=self.user1)
        
        stats_after = UserStats.objects.get(user=self.user1)
        self.assertEqual(stats_after.order_count, 2) # Unchanged!
        self.assertEqual(stats_after.total_spent, 200.0) # Unchanged!
