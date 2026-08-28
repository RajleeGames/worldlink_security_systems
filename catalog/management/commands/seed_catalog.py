from django.core.management.base import BaseCommand

from catalog.models import CatalogCategory


CATEGORIES = [
    {
        "name": "CCTV & Surveillance",
        "slug": "cctv-surveillance",
        "description": "Cameras, NVRs, DVRs, storage, monitoring and surveillance accessories.",
        "order": 1,
    },
    {
        "name": "Networking & Wi-Fi",
        "slug": "networking-wifi",
        "description": "Routers, switches, access points, fibre, racks and network infrastructure.",
        "order": 2,
    },
    {
        "name": "Access Control & Biometrics",
        "slug": "access-control-biometrics",
        "description": "Biometric readers, access controllers, locks, attendance and entry systems.",
        "order": 3,
    },
    {
        "name": "Electric Fence & Alarm",
        "slug": "electric-fence-alarm",
        "description": "Fence energizers, alarm panels, sensors, sirens and protection accessories.",
        "order": 4,
    },
    {
        "name": "Gate Automation",
        "slug": "gate-automation",
        "description": "Gate motors, barriers, remotes, photocells and automation accessories.",
        "order": 5,
    },
    {
        "name": "GPS Tracking",
        "slug": "gps-tracking",
        "description": "Vehicle tracking devices and related installation accessories.",
        "order": 6,
    },
    {
        "name": "Intercom & Communication",
        "slug": "intercom-communication",
        "description": "PABX, intercom, video door phone and communication equipment.",
        "order": 7,
    },
    {
        "name": "Cabling & Accessories",
        "slug": "cabling-accessories",
        "description": "Cables, connectors, power supplies, cabinets, mounts and installation accessories.",
        "order": 8,
    },
]


class Command(BaseCommand):
    help = "Create or update WorldLink shop hardware categories without creating fake products."

    def handle(self, *args, **options):
        for item in CATEGORIES:
            category, created = CatalogCategory.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "order": item["order"],
                    "is_active": True,
                },
            )
            action = "Created" if created else "Updated"
            self.stdout.write(f"{action}: {category.name}")

        self.stdout.write(self.style.SUCCESS("WorldLink catalog categories are ready."))
