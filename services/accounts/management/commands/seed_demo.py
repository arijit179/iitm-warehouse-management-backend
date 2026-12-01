import os
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from services.accounts.models import User
from services.occupancy.models import OccupancySnapshot
from services.shuttle.models import Shuttle
from services.warehouse.models import Location, Pallet

COLUMNS = ["A", "B", "C", "D", "E"]
ROWS = [1, 2, 3, 4, 5]

SAMPLE_PALLETS = [
    {"code": "B1", "pallet_number": "P-1001", "barcode": "BC-1001", "item_name": "Copper fittings", "quantity": 40},
    {"code": "B3", "pallet_number": "P-1002", "barcode": "BC-1002", "item_name": "Steel brackets", "quantity": 18},
    {"code": "C2", "pallet_number": "P-1003", "barcode": "BC-1003", "item_name": "LED housings", "quantity": 72},
    {"code": "C5", "pallet_number": "P-1004", "barcode": "BC-1004", "item_name": "Cable reels", "quantity": 6},
    {"code": "D1", "pallet_number": "P-1005", "barcode": "BC-1005", "item_name": "Filter cartridges", "quantity": 120},
    {"code": "D4", "pallet_number": "P-1006", "barcode": "BC-1006", "item_name": "Motor mounts", "quantity": 24},
    {"code": "E2", "pallet_number": "P-1007", "barcode": "BC-1007", "item_name": "Gasket kits", "quantity": 55},
    {"code": "E4", "pallet_number": "P-1008", "barcode": "BC-1008", "item_name": "Sensor packs", "quantity": 31},
]

# Occupied counts for the six days before today. Today uses live stock after seed.
HISTORY_OCCUPIED = [6, 7, 9, 8, 7, 8]


class Command(BaseCommand):
    help = "Idempotently create demo users, the 5x5 floor, shuttle, sample stock and occupancy history."

    def handle(self, *args, **options):
        with transaction.atomic():
            self._seed_users()
            self._seed_locations()
            self._seed_shuttle()
            self._seed_pallets()
            self._seed_history()
        self.stdout.write(self.style.SUCCESS("Demo data is ready."))

    def _seed_users(self):
        accounts = [
            ("EVAL_ADMIN_USERNAME", "EVAL_ADMIN_PASSWORD", "demo_admin", User.Role.ADMIN, True),
            ("EVAL_AUDITOR_USERNAME", "EVAL_AUDITOR_PASSWORD", "demo_auditor", User.Role.AUDITOR, False),
            ("EVAL_TECHNICIAN_USERNAME", "EVAL_TECHNICIAN_PASSWORD", "demo_technician", User.Role.TECHNICIAN, False),
        ]
        for user_env, pass_env, default_username, role, is_staff in accounts:
            username = os.environ.get(user_env) or default_username
            password = os.environ.get(pass_env)
            if not password:
                password = f"local-dev-{role}-pass"
                self.stdout.write(
                    self.style.WARNING(
                        f"{pass_env} is unset; created/updated {username} with a local development password only."
                    )
                )
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "is_staff": is_staff, "is_active": True},
            )
            user.role = role
            user.is_active = True
            user.is_staff = is_staff
            user.set_password(password)
            user.save()
            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} demo user {username} ({role}).")

    def _seed_locations(self):
        for column in COLUMNS:
            for row in ROWS:
                code = f"{column}{row}"
                kind = Location.Kind.TRANSFER if code == "A1" else Location.Kind.STORAGE
                Location.objects.get_or_create(
                    code=code,
                    defaults={"column": column, "row": row, "kind": kind},
                )

    def _seed_shuttle(self):
        Shuttle.objects.get_or_create(
            identifier="SHUTTLE-01",
            defaults={"status": "idle", "battery_percentage": 87},
        )

    def _seed_pallets(self):
        if Pallet.objects.filter(status=Pallet.Status.IN_STOCK).exists():
            self.stdout.write("In-stock pallets already present; leaving existing stock unchanged.")
            return
        for sample in SAMPLE_PALLETS:
            location = Location.objects.get(code=sample["code"])
            Pallet.objects.create(
                pallet_number=sample["pallet_number"],
                barcode=sample["barcode"],
                item_name=sample["item_name"],
                quantity=sample["quantity"],
                status=Pallet.Status.IN_STOCK,
                location=location,
            )
        self.stdout.write(f"Seeded {len(SAMPLE_PALLETS)} sample pallets.")

    def _seed_history(self):
        today = timezone.now().date()
        for index, occupied in enumerate(HISTORY_OCCUPIED):
            day = today - timedelta(days=6 - index)
            OccupancySnapshot.objects.get_or_create(
                day=day,
                defaults={"occupied": occupied, "free": 24 - occupied, "is_synthetic": True},
            )
        live_occupied = Pallet.objects.filter(status=Pallet.Status.IN_STOCK).count()
        OccupancySnapshot.objects.update_or_create(
            day=today,
            defaults={"occupied": live_occupied, "free": 24 - live_occupied, "is_synthetic": False},
        )
