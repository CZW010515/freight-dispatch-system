"""初始化测试数据：区域、管理员、调度员、司机、车辆、订单、分配、位置"""
import re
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
        # 区域（按毕设演示：仅保留 4 个区域）
        regions_data = [
            {'name': '华东区', 'code': 'EC'},
            {'name': '华南区', 'code': 'SC'},
            {'name': '华北区', 'code': 'NC'},
            {'name': '西南区', 'code': 'SW'},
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

        # 从根上统一司机账号：将旧格式（driver1、driver2）按区域迁移为 区域代码_driver序号（如 ec_driver1、nc_driver2）
        new_format_re = re.compile(r'^[a-z]{2}_driver(\d+)$')
        for region_code, region in regions.items():
            prefix = region_code.lower()
            drivers_in_region = list(Driver.objects.filter(region=region).select_related('user'))
            used_indices = set()
            old_format_drivers = []
            for d in drivers_in_region:
                uname = d.user.username
                m = new_format_re.match(uname)
                if m and uname.startswith(prefix + '_'):
                    used_indices.add(int(m.group(1)))
                else:
                    old_format_drivers.append(d)
            old_format_drivers.sort(key=lambda x: x.user_id)
            next_idx = 1
            for d in old_format_drivers:
                while next_idx in used_indices:
                    next_idx += 1
                new_uname = f'{prefix}_driver{next_idx}'
                while User.objects.filter(username=new_uname).exclude(id=d.user_id).exists():
                    used_indices.add(next_idx)
                    next_idx += 1
                    new_uname = f'{prefix}_driver{next_idx}'
                used_indices.add(next_idx)
                next_idx += 1
                if d.user.username != new_uname:
                    old_uname = d.user.username
                    d.user.username = new_uname
                    d.user.email = f'{new_uname}@test.com'
                    d.user.save(update_fields=['username', 'email'])
                    self.stdout.write(f'Driver username: {old_uname} -> {new_uname}')

        # 司机与车辆（每区 6 个司机），车牌号格式：省份简称+字母+5位数字（类真实车牌）
        region_plate_prefix = {'EC': '沪A', 'SC': '粤B', 'NC': '京C', 'SW': '川D'}
        driver_password = 'driver123'
        region_codes = list(regions.keys())
        vehicles = []
        for region_code in region_codes:
            prefix = region_plate_prefix.get(region_code, f'{region_code}')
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
                    defaults={'license_no': f'{prefix}{idx:05d}', 'region': regions[region_code]}
                )
                plate_no = f'{prefix}{idx:05d}'
                vehicle = Vehicle.objects.filter(driver=driver).first()
                if vehicle:
                    if vehicle.plate_no != plate_no:
                        vehicle.plate_no = plate_no
                        vehicle.save(update_fields=['plate_no'])
                    v_created = False
                else:
                    vehicle, v_created = Vehicle.objects.get_or_create(
                        plate_no=plate_no,
                        defaults={'driver': driver, 'is_available': True}
                    )
                # 少量车辆设为不可用
                if v_created and random.random() < 0.15:
                    vehicle.is_available = False
                    vehicle.save(update_fields=['is_available'])
                vehicles.append(vehicle)
                if created or d_created or v_created:
                    self.stdout.write(f'Upsert {uname} / {driver_password} -> {vehicle.plate_no}')

        # 订单（每区 25 条，仅保留极少数非 pending，用于演示）
        origins = ['上海仓库', '广州仓库', '北京仓库', '成都仓库', '西安仓库', '南京仓库', '深圳仓库', '天津仓库']
        destinations = ['杭州收货点', '佛山收货点', '廊坊收货点', '绵阳收货点', '咸阳收货点', '苏州收货点', '东莞收货点', '唐山收货点']
        cargoes = ['电子产品', '服装', '食品', '家电', '建材', '日用品', '医药用品', '汽配']
        created_orders = 0
        for region_code in region_codes:
            for i in range(1, 26):
                order_no = f'FD{region_code}{i:06d}'
                # 默认全部初始化为 pending，后面再挑 3 条改为已分配/在途/已送达
                status_choice = 'pending'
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

        # 为了保证每次演示数据一致：清理历史分配/调度记录/位置，并把所有订单先重置为 pending
        OrderAssignment.objects.all().delete()
        DispatchRecord.objects.all().delete()
        LocationLog.objects.all().delete()
        Order.objects.all().update(status='pending')

        # 每个区域仅保留 1 条“已分配”订单：分配给该区域的第一个司机（xx_driver1）
        special_orders: list[Order] = []
        for region_code in region_codes:
            order_no = f'FD{region_code}{1:06d}'  # 每区第 1 条订单作为示例
            order = Order.objects.filter(order_no=order_no).first()
            if not order:
                continue
            if order.status != 'assigned':
                order.status = 'assigned'
                order.save(update_fields=['status'])
            special_orders.append(order)
            self.stdout.write(f'Order {order.order_no} status -> assigned')

        # 分配/调度记录/位置（仅对这 4 条 assigned 订单进行补全）
        dispatcher_all = User.objects.filter(username='dispatcher_all').first()
        for order in special_orders:
            # 固定分配给该区域第一个司机的车辆，保证演示稳定：ec_driver1/sc_driver1/nc_driver1/sw_driver1
            prefix = order.region.code.lower()
            driver_username = f'{prefix}_driver1'
            driver = Driver.objects.filter(user__username=driver_username).select_related('user').first()
            vehicle = None
            if driver:
                vehicle = Vehicle.objects.filter(driver=driver).first()
            if not vehicle:
                # 兜底：找同区域任意车辆
                region_vehicle_candidates = [v for v in vehicles if v.driver and v.driver.region_id == order.region_id]
                vehicle = random.choice(region_vehicle_candidates) if region_vehicle_candidates else random.choice(vehicles)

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
