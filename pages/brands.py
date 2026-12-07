from django.db.models import Q

BRANDS = {'dahua': {'slug': 'dahua', 'name': 'Dahua', 'category': 'CCTV & video surveillance', 'description': 'IP and HDCVI cameras, DVR and NVR recorders, mobile monitoring and maintenance.'}, 'hikvision': {'slug': 'hikvision', 'name': 'Hikvision', 'category': 'CCTV & video surveillance', 'description': 'IP and analogue surveillance, recording, remote viewing and technical support.'}, 'navtelecom': {'slug': 'navtelecom', 'name': 'Navtelecom', 'category': 'GPS & fleet tracking', 'description': 'Vehicle tracking, telematics devices, fleet monitoring and configuration.'}, 'mikrotik': {'slug': 'mikrotik', 'name': 'MikroTik', 'category': 'Routing & wireless networking', 'description': 'Router configuration, hotspots, bandwidth management and network security.'}, 'cisco': {'slug': 'cisco', 'name': 'Cisco', 'category': 'Enterprise networking', 'description': 'Switching, routing, network infrastructure and troubleshooting.'}}

def brand_certifications(queryset, brand):
    return queryset.filter(Q(brand=brand["slug"]) | Q(brand="", issuer__icontains=brand["name"]) | Q(brand="", name__icontains=brand["name"]))
