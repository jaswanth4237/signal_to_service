import time
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from decimal import Decimal
from django.db.models import F
from orders.models import Order, UserStats

class Command(BaseCommand):
    help = 'Benchmarks the performance of signals vs service layer approaches.'

    def handle(self, *args, **options):
        # Cleanup any previous runs
        User.objects.filter(username__in=['signal_user', 'service_user']).delete()
        
        # Setup test users
        user_signal = User.objects.create_user('signal_user', 's@e.com', 'pwd')
        user_service = User.objects.create_user('service_user', 'svc@e.com', 'pwd')
        
        # 1. Signal Simulation
        # Simulate N+1 individual updates as a signal would do
        start_time_signal = time.time()
        for i in range(1000):
            order = Order.objects.create(user=user_signal, total=10.0)
            # Simulate the signal updating the stats
            stats, _ = UserStats.objects.get_or_create(user=user_signal)
            stats.order_count += 1
            stats.total_spent += Decimal(str(order.total))
            stats.save()
        signal_time = time.time() - start_time_signal
        
        # 2. Optimized Service Layer
        start_time_service = time.time()
        # Use bulk create which is faster and bypasses signals
        orders = [Order(user=user_service, total=10.0) for _ in range(1000)]
        Order.objects.bulk_create(orders)
        
        # Single bulk update using F() expressions
        stats, created = UserStats.objects.get_or_create(user=user_service)
        UserStats.objects.filter(user=user_service).update(
            order_count=F('order_count') + 1000,
            total_spent=F('total_spent') + Decimal('10000.0')
        )
        service_time = time.time() - start_time_service
        
        speedup = signal_time / service_time if service_time > 0 else float('inf')
        
        self.stdout.write(f"Signal approach time: {signal_time:.4f}s")
        self.stdout.write(f"Optimized service time: {service_time:.4f}s")
        self.stdout.write(f"Speedup factor: {speedup:.2f}x")
        
        # Cleanup
        user_signal.delete()
        user_service.delete()
