"""初始化测试数据：区域、管理员、调度员、司机、车辆、订单、分配、位置"""
import random
from django.core.management.base import BaseCommand
from accounts.models import User, Region, Dispatcher, Driver
from vehicles.models import Vehicle
from orders.models import Order
from orders.models import OrderAssignment
from dispatch.models import DispatchRecord
from locations.models import LocationLog


class Command(BaseCommand):
    help = 'Initialize regions and test users'

    def handle(self, *args, **options):
        random.seed(20260309)

        # 区域
        regions_data = [
            {'name': '华东区', 'code': 'EC'},
            {'name': '华南区', 'code': 'SC'},
            {'name': '华北区', 'code': 'NC'},
            {'name': '西南区', 'code': 'SW'},
            {'name': '西北区', 'code': 'NW'},
        ]
        regions = {}
        for r in regions_data:
            region, _ = Region.objects.get_or_create(code=r['code'], defaults=r)
            regions[r['code']] = region
            self.stdout.write(f'Region: {region.name}')

        # 管理员
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'role': 'admin',
                'email': 'admin@test.com',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write('Created admin / admin123')

        # 调度员（每个区域一个，外加一个“全区域”调度员）
        dispatcher_specs = [
            ('dispatcher1', 'disp123', 'EC'),
            ('dispatcher2', 'disp123', 'SC'),
            ('dispatcher3', 'disp123', 'NC'),
            ('dispatcher4', 'disp123', 'SW'),
            ('dispatcher5', 'disp123', 'NW'),
            ('dispatcher_all', 'disp123', None),
        ]
        dispatchers = []
        for uname, pwd, region_code in dispatcher_specs:
            disp, created = User.objects.get_or_create(
                username=uname,
                defaults={'role': 'dispatcher', 'email': f'{uname}@test.com'}
            )
            if created:
                disp.set_password(pwd)
                disp.save()
                Dispatcher.objects.create(user=disp, region=regions.get(region_code) if region_code else None)
                self.stdout.write(f'Created {uname} / {pwd} ({region_code or "ALL"})')
            dispatchers.append(disp)

        # 司机与车辆（每区 6 个司机）
        driver_password = 'driver123'
        region_codes = list(regions.keys())
        vehicles = []
        for region_code in region_codes:
            for idx in range(1, 7):
                uname = f'{region_code.lower()}_driver{idx}'
                user, created = User.objects.get_or_create(
                    username=uname,
                    defaults={'role': 'driver', 'email': f'{uname}@test.com'}
                )
                if created:
                    user.set_password(driver_password)
                    user.save()
                driver, d_created = Driver.objects.get_or_create(
                    user=user,
                    defaults={'license_no': f'{region_code}{idx:04d}', 'region': regions[region_code]}
                )
                vehicle, v_created = Vehicle.objects.get_or_create(
                    plate_no=f'{region_code}{idx:05d}',
                    defaults={'driver': driver, 'is_available': True}
                )
                # 少量车辆设为不可用
                if v_created and random.random() < 0.15:
                    vehicle.is_available = False
                    vehicle.save(update_fields=['is_available'])
                vehicles.append(vehicle)
                if created or d_created or v_created:
                    self.stdout.write(f'Upsert {uname} / {driver_password} -> {vehicle.plate_no}')

        # 订单（每区 25 条，混合状态）
        origins = ['上海仓库', '广州仓库', '北京仓库', '成都仓库', '西安仓库', '南京仓库', '深圳仓库', '天津仓库']
        destinations = ['杭州收货点', '佛山收货点', '廊坊收货点', '绵阳收货点', '咸阳收货点', '苏州收货点', '东莞收货点', '唐山收货点']
        cargoes = ['电子产品', '服装', '食品', '家电', '建材', '日用品', '医药用品', '汽配']
        statuses = ['pending', 'assigned', 'in_transit', 'delivered']
        created_orders = 0
        for region_code in region_codes:
            for i in range(1, 26):
                order_no = f'FD{region_code}{i:06d}'
                status_choice = random.choices(statuses, weights=[45, 25, 20, 10], k=1)[0]
                priority = random.choices([1, 2, 3], weights=[25, 55, 20], k=1)[0]
                origin = f'{random.choice(origins)}{random.randint(1, 20)}'
                dest = f'{random.choice(destinations)}{random.randint(1, 30)}'
                cargo = random.choice(cargoes)
                weight = round(random.uniform(100, 8000), 2)
                fee = round(weight * random.uniform(0.35, 0.9), 2)
                order, o_created = Order.objects.get_or_create(
                    order_no=order_no,
                    defaults={
                        'origin': origin,
                        'destination': dest,
                        'cargo_desc': cargo,
                        'weight_kg': weight,
                        'priority': priority,
                        'region': regions[region_code],
                        'status': status_choice,
                        'freight_fee': fee,
                    }
                )
                if o_created:
                    created_orders += 1
        self.stdout.write(f'Orders upserted. Newly created: {created_orders}')

        # 分配/调度记录/位置（对 assigned/in_transit/delivered 的订单进行补全）
        dispatcher_all = User.objects.filter(username='dispatcher_all').first()
        for order in Order.objects.exclude(status='pending').select_related('region'):
            # 为该订单挑一个同区域可用车辆（不够就随便找一个）
            region_vehicle_candidates = [v for v in vehicles if v.driver and v.driver.region_id == order.region_id]
            if not region_vehicle_candidates:
                region_vehicle_candidates = vehicles
            vehicle = random.choice(region_vehicle_candidates)
            assigned_by = dispatcher_all or random.choice(dispatchers)

            OrderAssignment.objects.get_or_create(
                order=order,
                defaults={'vehicle': vehicle, 'assigned_by': assigned_by, 'status': 'active'}
            )
            DispatchRecord.objects.get_or_create(
                order=order,
                vehicle=vehicle,
                dispatcher=assigned_by,
                action='assign',
                defaults={'detail': f'初始化分配至 {vehicle.plate_no}'}
            )

            # 生成 3~8 条位置上报
            point_count = random.randint(3, 8)
            base_lat = float(random.uniform(23.0, 40.0))
            base_lng = float(random.uniform(102.0, 121.0))
            for p in range(point_count):
                lat = round(base_lat + random.uniform(-0.3, 0.3), 6)
                lng = round(base_lng + random.uniform(-0.3, 0.3), 6)
                is_arrived = (order.status == 'delivered' and p == point_count - 1)
                LocationLog.objects.create(
                    vehicle=vehicle,
                    lat=lat,
                    lng=lng,
                    speed=round(random.uniform(0, 90), 2),
                    is_arrived=is_arrived,
                )

            if order.status in ('in_transit', 'delivered'):
                DispatchRecord.objects.get_or_create(
                    order=order,
                    vehicle=vehicle,
                    dispatcher=assigned_by,
                    action='update_status',
                    defaults={'detail': f'初始化状态为 {order.status}'}
                )

        self.stdout.write(self.style.SUCCESS('Init data done.'))
