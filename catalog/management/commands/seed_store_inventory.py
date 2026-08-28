from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import CatalogCategory, CatalogProduct


CATEGORIES = [
    {
        "name": "CCTV & Surveillance",
        "slug": "cctv-surveillance",
        "description": "Cameras, DVRs, NVRs, storage, monitoring and surveillance accessories.",
        "order": 1,
    },
    {
        "name": "Networking & Wi-Fi",
        "slug": "networking-wifi",
        "description": "Routers, switches, access points, outdoor wireless links and network infrastructure.",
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
        "description": "Network cable, patch cords, connectors, CCTV power supplies and installation accessories.",
        "order": 8,
    },
    {
        "name": "Computer Accessories",
        "slug": "computer-accessories",
        "description": "Wired and wireless mice, gaming mice, keyboards and everyday computer accessories.",
        "order": 9,
    },
]


def product(
    *,
    category,
    slug,
    name,
    brand,
    sku,
    model,
    short,
    description,
    features,
    specs,
    order,
    seo_title="",
    seo_description="",
):
    return {
        "category": category,
        "slug": slug,
        "name": name,
        "brand": brand,
        "sku": sku,
        "model_number": model,
        "short_description": short,
        "description": description,
        "key_features": "\n".join(features),
        "specifications": "\n".join(specs),
        "order": order,
        "seo_title": seo_title or name[:70],
        "seo_description": (
            seo_description
            or short[:170]
        ),
    }


PRODUCTS = [
    # =========================================================
    # DAHUA DVR / XVR
    # =========================================================
    product(
        category="cctv-surveillance",
        slug="dahua-xvr1b04-i-4-channel-1080p-dvr",
        name="Dahua XVR1B04-I 4-Channel 1080P DVR",
        brand="Dahua",
        sku="WL-DH-XVR1B04-I",
        model="XVR1B04-I",
        short="4-channel Dahua penta-brid DVR for 1080P-class HDCVI/AHD/TVI/CVBS systems with optional IP camera channels.",
        description=(
            "A compact entry-level Dahua recorder for small analogue CCTV installations. "
            "It accepts HDCVI, AHD, TVI and CVBS cameras through four BNC inputs and can also "
            "add IP camera channels. It is a good match for simple 2MP/1080P camera systems "
            "where a full 5MP recorder is not required."
        ),
        features=[
            "4 analogue BNC camera inputs",
            "HDCVI / AHD / TVI / CVBS auto-detection",
            "1080N / 720P recording class",
            "Up to 5 IP camera channels when extended",
            "IP camera input up to 2MP",
            "Smart H.265+ / H.265 / Smart H.264+ / H.264",
            "SMD Plus human and vehicle filtering",
            "HDMI and VGA video output",
            "P2P mobile viewing support",
            "1 HDD bay",
        ],
        specs=[
            "Analogue channels: 4",
            "Analogue input: BNC",
            "Recording resolution: 1080N / 720P",
            "IP camera access: Up to 5 channels",
            "IP camera resolution: Up to 2MP",
            "Incoming IP bandwidth: 20 Mbps",
            "Video output: HDMI + VGA",
            "Storage: 1 SATA HDD bay",
            "Network: RJ45 Ethernet",
        ],
        order=10,
        seo_title="Dahua 4 Channel 1080P DVR XVR1B04-I | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-xvr1b08-i-8-channel-1080p-dvr",
        name="Dahua XVR1B08-I 8-Channel 1080P DVR",
        brand="Dahua",
        sku="WL-DH-XVR1B08-I",
        model="XVR1B08-I",
        short="8-channel Dahua penta-brid recorder for 1080P analogue CCTV installations with additional IP camera support.",
        description=(
            "An eight-channel Dahua recorder for homes, offices, shops and small commercial "
            "installations using 1080P-class analogue cameras. The recorder accepts multiple "
            "analogue video standards and can be expanded with IP cameras for hybrid systems."
        ),
        features=[
            "8 analogue BNC camera inputs",
            "HDCVI / AHD / TVI / CVBS support",
            "1080N / 720P recording class",
            "Up to 10 IP camera channels when extended",
            "H.265 / H.264 family compression",
            "SMD Plus support",
            "HDMI and VGA output",
            "Remote mobile monitoring support",
            "Hybrid analogue and IP operation",
            "1 HDD storage bay",
        ],
        specs=[
            "Analogue channels: 8",
            "Analogue input: BNC",
            "Camera standards: HDCVI / AHD / TVI / CVBS",
            "IP camera access: Up to 10 channels",
            "Incoming IP bandwidth: Up to 40 Mbps",
            "Video output: HDMI + VGA",
            "Storage: 1 SATA HDD bay",
            "Network: RJ45 Ethernet",
        ],
        order=20,
        seo_title="Dahua 8 Channel 1080P DVR XVR1B08-I | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-xvr5104hs-i3-4-channel-5mp-dvr",
        name="Dahua XVR5104HS-I3 4-Channel 5MP DVR",
        brand="Dahua",
        sku="WL-DH-XVR5104HS-I3",
        model="XVR5104HS-I3",
        short="4-channel Dahua WizSense penta-brid DVR supporting 5M-N/1080P analogue recording and IP cameras up to 6MP.",
        description=(
            "A higher-resolution four-channel Dahua XVR for installations that need more detail "
            "than a basic 1080P recorder. It supports common analogue camera standards, 5M-N "
            "recording and additional IP camera channels up to 6MP."
        ),
        features=[
            "4 analogue camera channels",
            "5M-N / 1080P recording support",
            "HDCVI / AHD / TVI / CVBS / IP inputs",
            "Up to 6 IP camera channels",
            "IP cameras up to 6MP",
            "H.265+ / H.265 compression",
            "SMD Plus",
            "Perimeter protection support",
            "Face recognition support",
            "HDMI and VGA output",
        ],
        specs=[
            "Analogue channels: 4",
            "Maximum analogue class: 5M-N / 1080P",
            "IP camera access: Up to 6 channels",
            "IP camera resolution: Up to 6MP",
            "Incoming IP bandwidth: Up to 32 Mbps",
            "Storage: 1 SATA HDD bay",
            "Network: RJ45 Ethernet",
            "Video output: HDMI + VGA",
        ],
        order=30,
        seo_title="Dahua 4 Channel 5MP DVR XVR5104HS-I3 | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-xvr5108hs-i3-t-8-channel-5mp-dvr",
        name="Dahua XVR5108HS-I3/T 8-Channel 5MP DVR",
        brand="Dahua",
        sku="WL-DH-XVR5108HS-I3-T",
        model="XVR5108HS-I3/T",
        short="8-channel Dahua WizSense DVR with 5MP-value/1080P recording, up to 12 IP cameras and one HDD bay.",
        description=(
            "A flexible eight-channel Dahua recorder for Full-Color and other compatible analogue "
            "camera installations. It supports 5MP-value recording, additional IP cameras and "
            "Dahua AI functions for a more capable hybrid CCTV system."
        ),
        features=[
            "8 analogue video inputs",
            "5M-N / 1080P recording",
            "Up to 12 IP camera channels",
            "IP cameras up to 6MP",
            "HDCVI / AHD / TVI / CVBS / IP",
            "AcuPick / SMD / perimeter protection functions",
            "H.265+ / H.265 compression",
            "1 HDD bay",
            "HDD capacity up to 16TB",
            "Remote mobile monitoring",
        ],
        specs=[
            "Analogue channels: 8",
            "Maximum analogue input class: 5MP",
            "IP camera access: Up to 12 channels",
            "IP camera resolution: Up to 6MP",
            "Storage bays: 1",
            "Maximum HDD capacity: Up to 16TB",
            "Video output: HDMI + VGA",
            "Network: RJ45 Ethernet",
        ],
        order=40,
        seo_title="Dahua 8 Channel 5MP DVR XVR5108HS-I3/T | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-xvr5116hs-i3-t-16-channel-5mp-dvr",
        name="Dahua XVR5116HS-I3/T 16-Channel 5MP DVR",
        brand="Dahua",
        sku="WL-DH-XVR5116HS-I3-T",
        model="XVR5116HS-I3/T",
        short="16-channel Dahua WizSense DVR for larger analogue CCTV systems with 5MP-value recording and up to 24 IP channels.",
        description=(
            "A sixteen-channel Dahua recorder for larger homes, compounds, offices, schools and "
            "commercial CCTV installations. It supports 5MP-value analogue recording, hybrid IP "
            "expansion and 4K-capable HDMI output."
        ),
        features=[
            "16 analogue video inputs",
            "5M-N / 1080P recording",
            "Up to 24 IP camera channels",
            "IP cameras up to 6MP",
            "HDCVI / AHD / TVI / CVBS / IP",
            "AcuPick and SMD Plus support",
            "Perimeter protection",
            "H.265+ compression",
            "4K HDMI display output",
            "1 HDD bay up to 16TB",
        ],
        specs=[
            "Analogue channels: 16",
            "IP camera access: Up to 24 channels",
            "IP camera resolution: Up to 6MP",
            "Storage bays: 1",
            "Maximum HDD capacity: Up to 16TB",
            "HDMI output: Up to 3840 × 2160",
            "VGA output: Supported",
            "Network: RJ45 Ethernet",
        ],
        order=50,
        seo_title="Dahua 16 Channel 5MP DVR XVR5116HS-I3/T | WorldLink",
    ),

    # =========================================================
    # DAHUA NVR
    # =========================================================
    product(
        category="cctv-surveillance",
        slug="dahua-nvr4104hs-p-ei-4-channel-4poe-nvr",
        name="Dahua NVR4104HS-P-EI 4-Channel 4PoE NVR",
        brand="Dahua",
        sku="WL-DH-NVR4104HS-P-EI",
        model="NVR4104HS-P-EI",
        short="4-channel Dahua WizSense network recorder with 4 built-in PoE ports and support for high-resolution IP cameras up to 16MP.",
        description=(
            "A compact PoE NVR for four-camera IP CCTV installations. Compatible cameras can "
            "connect directly to its PoE ports for network data and power, making it ideal for "
            "small professional IP surveillance systems."
        ),
        features=[
            "4 IP camera channels",
            "4 built-in PoE ports",
            "IP cameras up to 16MP",
            "Smart H.265+ / H.265",
            "WizSense AI features",
            "SMD and perimeter protection support",
            "Face detection and recognition support",
            "1 HDD bay",
            "HDD capacity up to 20TB",
            "HDMI and VGA output",
        ],
        specs=[
            "IP channels: 4",
            "PoE ports: 4",
            "Maximum camera resolution: Up to 16MP",
            "Incoming bandwidth: Up to 80 Mbps",
            "Storage bays: 1",
            "Maximum HDD capacity: Up to 20TB",
            "Video output: HDMI + VGA",
            "Network: RJ45 Ethernet",
        ],
        order=60,
        seo_title="Dahua 4 Channel 4PoE NVR NVR4104HS-P-EI | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-nvr4108hs-8p-ei-8-channel-8poe-nvr",
        name="Dahua NVR4108HS-8P-EI 8-Channel 8PoE NVR",
        brand="Dahua",
        sku="WL-DH-NVR4108HS-8P-EI",
        model="NVR4108HS-8P-EI",
        short="8-channel Dahua WizSense NVR with 8 PoE ports, up to 16MP camera support and 256Mbps bandwidth.",
        description=(
            "An eight-channel PoE network recorder suitable for 2MP, 4MP, 5MP, 8MP and higher "
            "resolution Dahua IP camera systems. Eight built-in PoE ports simplify installation "
            "by connecting compatible cameras directly to the recorder."
        ),
        features=[
            "8 IP camera channels",
            "8 built-in PoE ports",
            "Supports cameras up to 16MP",
            "Up to 256 Mbps bandwidth",
            "Smart H.265+ / H.265",
            "WizSense AI functions",
            "4K-class camera compatibility",
            "1 HDD bay",
            "HDD capacity up to 20TB",
            "ONVIF camera support",
        ],
        specs=[
            "IP channels: 8",
            "PoE ports: 8",
            "Maximum camera resolution: Up to 16MP",
            "Maximum bandwidth: 256 Mbps",
            "Storage bays: 1",
            "Maximum HDD capacity: Up to 20TB",
            "Compression: Smart H.265+ / H.265 / H.264",
            "Video output: HDMI + VGA",
        ],
        order=70,
        seo_title="Dahua 8 Channel 8PoE NVR NVR4108HS-8P-EI | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-nvr4208-8p-ei-8-channel-2hdd-nvr",
        name="Dahua NVR4208-8P-EI 8-Channel 8PoE 2-HDD NVR",
        brand="Dahua",
        sku="WL-DH-NVR4208-8P-EI",
        model="NVR4208-8P-EI",
        short="8-channel Dahua WizSense PoE NVR with two HDD bays, up to 16MP camera support and 256Mbps bandwidth.",
        description=(
            "An eight-channel NVR for installations that need more recording storage than a "
            "single-HDD recorder. It provides eight PoE ports, two HDD bays and supports IP "
            "camera resolutions up to 16MP."
        ),
        features=[
            "8 IP camera channels",
            "8 built-in PoE ports",
            "2 HDD bays",
            "Up to 20TB per HDD",
            "IP cameras up to 16MP",
            "Up to 256 Mbps bandwidth",
            "Smart H.265+ compression",
            "WizSense AI functions",
            "HDMI and VGA outputs",
            "ONVIF interoperability",
        ],
        specs=[
            "IP channels: 8",
            "PoE ports: 8",
            "Maximum camera resolution: Up to 16MP",
            "Bandwidth: Up to 256 Mbps",
            "Storage bays: 2",
            "Maximum HDD capacity: Up to 20TB per bay",
            "HDMI: Up to 3840 × 2160",
            "Network: RJ45 Ethernet",
        ],
        order=80,
        seo_title="Dahua 8 Channel 2-HDD NVR NVR4208-8P-EI | WorldLink",
    ),
    product(
        category="cctv-surveillance",
        slug="dahua-nvr4216-16p-ei-16-channel-16poe-nvr",
        name="Dahua NVR4216-16P-EI 16-Channel 16PoE NVR",
        brand="Dahua",
        sku="WL-DH-NVR4216-16P-EI",
        model="NVR4216-16P-EI",
        short="16-channel Dahua WizSense NVR with 16 PoE ports, two HDD bays, 256Mbps bandwidth and camera support up to 16MP.",
        description=(
            "A professional sixteen-channel Dahua PoE recorder for larger IP CCTV installations. "
            "It combines sixteen PoE ports, two HDD bays and high-resolution camera support for "
            "schools, offices, compounds, warehouses and commercial sites."
        ),
        features=[
            "16 IP camera channels",
            "16 built-in PoE ports",
            "Supports IP cameras up to 16MP",
            "Up to 256 Mbps bandwidth",
            "2 HDD bays",
            "Up to 20TB per HDD",
            "Smart H.265+ compression",
            "WizSense AI features",
            "4K HDMI output",
            "ONVIF interoperability",
        ],
        specs=[
            "IP channels: 16",
            "PoE ports: 16",
            "Maximum camera resolution: Up to 16MP",
            "Maximum bandwidth: 256 Mbps",
            "Storage bays: 2",
            "Maximum HDD capacity: Up to 20TB per bay",
            "HDMI: Up to 3840 × 2160",
            "VGA: Supported",
        ],
        order=90,
        seo_title="Dahua 16 Channel 16PoE NVR NVR4216-16P-EI | WorldLink",
    ),

    # =========================================================
    # NETWORK CABLE
    # =========================================================
    product(
        category="cabling-accessories",
        slug="easynet-cat6-indoor-network-cable-305m",
        name="EasyNet CAT6 Indoor Network Cable 305m",
        brand="EasyNet",
        sku="WL-EASYNET-CAT6-IN-305",
        model="CAT6 Indoor 305m",
        short="305m EasyNet CAT6 indoor network cable roll for CCTV, routers, switches, access points and structured cabling.",
        description=(
            "EasyNet CAT6 indoor cable stock item for Ethernet and IP CCTV installation work. "
            "Because EasyNet cable specifications can vary by stock batch, confirm the conductor "
            "material, AWG, jacket material and certification printed on the actual box before "
            "publishing those details to customers."
        ),
        features=[
            "CAT6 network cable",
            "305 metre roll",
            "Indoor installation use",
            "Suitable for Ethernet network installation",
            "Suitable for compatible IP CCTV cabling",
            "Exact conductor and jacket specification should be confirmed from stock label",
        ],
        specs=[
            "Length: 305m",
            "Category: CAT6",
            "Application: Indoor",
            "Cable construction: Verify actual EasyNet stock label",
            "Conductor material: Verify actual EasyNet stock label",
            "AWG: Verify actual EasyNet stock label",
        ],
        order=1,
        seo_title="EasyNet CAT6 Indoor Network Cable 305m | WorldLink",
    ),
    product(
        category="cabling-accessories",
        slug="easynet-cat6-outdoor-network-cable-305m",
        name="EasyNet CAT6 Outdoor Network Cable 305m",
        brand="EasyNet",
        sku="WL-EASYNET-CAT6-OUT-305",
        model="CAT6 Outdoor 305m",
        short="305m EasyNet CAT6 outdoor network cable roll for outdoor CCTV, access points and Ethernet installation.",
        description=(
            "EasyNet CAT6 outdoor cable stock item for outdoor Ethernet and IP CCTV installations. "
            "Confirm the exact sheath, conductor material, AWG and weather rating from the actual "
            "EasyNet box before publishing detailed technical claims."
        ),
        features=[
            "CAT6 network cable",
            "305 metre roll",
            "Outdoor installation use",
            "Suitable for compatible IP CCTV networks",
            "Suitable for outdoor access-point cabling",
            "Exact sheath and conductor specification should be confirmed from stock label",
        ],
        specs=[
            "Length: 305m",
            "Category: CAT6",
            "Application: Outdoor",
            "Outer sheath: Verify actual EasyNet stock label",
            "Conductor material: Verify actual EasyNet stock label",
            "AWG: Verify actual EasyNet stock label",
        ],
        order=2,
        seo_title="EasyNet CAT6 Outdoor Network Cable 305m | WorldLink",
    ),

    product(
        category="cabling-accessories",
        slug="dahua-pfm923i-6un-c-305m-indoor-cat6-cable",
        name="Dahua PFM923I-6UN-C 305m Indoor CAT6 UTP Cable",
        brand="Dahua",
        sku="WL-DH-PFM923I-6UN-C",
        model="PFM923I-6UN-C",
        short="305m white CAT6 U/UTP network cable with oxygen-free copper conductors and LSZH outer sheath.",
        description=(
            "Professional 305-metre CAT6 network cable for structured cabling, CCTV IP camera "
            "installations, access points, switches and general Ethernet networks. This indoor "
            "Dahua cable uses oxygen-free copper conductors and an LSZH sheath."
        ),
        features=[
            "305 metre CAT6 cable",
            "U/UTP construction",
            "Oxygen-free copper conductor",
            "LSZH outer sheath",
            "White indoor cable",
            "Supports Power over Ethernet applications",
            "CAT6 transmission performance",
            "CPR Eca class",
        ],
        specs=[
            "Length: 305m",
            "Category: CAT6",
            "Cable type: U/UTP",
            "Conductor: Oxygen-free copper",
            "Conductor diameter: 0.53mm class",
            "Sheath: LSZH",
            "Colour: White",
            "Application: Indoor structured cabling",
        ],
        order=10,
        seo_title="Dahua 305m Indoor CAT6 Cable PFM923I-6UN-C | WorldLink",
    ),
    product(
        category="cabling-accessories",
        slug="dahua-pfm920-6u-305m-outdoor-cat6-cable",
        name="Dahua PFM920-6U 305m Outdoor CAT6 UTP Cable",
        brand="Dahua",
        sku="WL-DH-PFM920-6U",
        model="PFM920-6U",
        short="305m black outdoor CAT6 U/UTP network cable with oxygen-free copper conductor and weather-resistant PE sheath.",
        description=(
            "Outdoor CAT6 network cable for IP cameras, outdoor access points, building links "
            "and other Ethernet installations. The black PE sheath is designed for outdoor use "
            "and the cable supports Power over Ethernet applications."
        ),
        features=[
            "305 metre outdoor CAT6 cable",
            "U/UTP construction",
            "Oxygen-free copper conductor",
            "Black PE outer sheath",
            "Designed for outdoor installations",
            "Supports Power over Ethernet applications",
            "23AWG class conductor",
            "CAT6 network performance",
        ],
        specs=[
            "Length: 305m",
            "Category: CAT6",
            "Cable type: U/UTP",
            "Conductor: Oxygen-free copper",
            "Conductor class: 23AWG",
            "Outer sheath: PE / outdoor",
            "Colour: Black",
            "Application: Outdoor Ethernet and IP CCTV",
        ],
        order=20,
        seo_title="Dahua 305m Outdoor CAT6 Cable PFM920-6U | WorldLink",
    ),

    # =========================================================
    # TP-LINK INDOOR ROUTERS
    # =========================================================
    product(
        category="networking-wifi",
        slug="tp-link-tl-wr841n-n300-wireless-router",
        name="TP-Link TL-WR841N N300 Wireless Router",
        brand="TP-Link",
        sku="WL-TPL-WR841N",
        model="TL-WR841N",
        short="Affordable 2.4GHz Wireless N router for homes and small offices with up to 300Mbps Wi-Fi.",
        description=(
            "A practical entry-level TP-Link wireless router for everyday browsing, phones, "
            "computers, smart devices and small-office internet sharing."
        ),
        features=[
            "Wireless N Wi-Fi",
            "Up to 300Mbps on 2.4GHz",
            "Indoor home and office router",
            "Multiple LAN ports",
            "Access Point mode support on compatible versions",
            "Web-based configuration",
            "TP-Link wireless security features",
        ],
        specs=[
            "Wi-Fi class: N300",
            "Wireless band: 2.4GHz",
            "Maximum Wi-Fi rate: Up to 300Mbps",
            "Installation: Indoor",
            "Use: Home / small office",
        ],
        order=10,
        seo_title="TP-Link TL-WR841N N300 Wi-Fi Router | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-archer-c64-ac1200-gigabit-router",
        name="TP-Link Archer C64 AC1200 Gigabit Router",
        brand="TP-Link",
        sku="WL-TPL-ARCHER-C64",
        model="Archer C64",
        short="Dual-band AC1200 TP-Link router with Gigabit Ethernet for faster home and office Wi-Fi networks.",
        description=(
            "A dual-band Gigabit TP-Link router for users who need better speed and capacity than "
            "basic 2.4GHz Wireless N equipment. Suitable for internet connections, streaming, "
            "office devices and general home networking."
        ),
        features=[
            "AC1200 dual-band Wi-Fi",
            "2.4GHz and 5GHz wireless",
            "Gigabit Ethernet",
            "Multiple external antennas",
            "Access Point mode",
            "TP-Link Tether management support",
            "Suitable for homes and small offices",
        ],
        specs=[
            "Wi-Fi class: AC1200",
            "Bands: 2.4GHz + 5GHz",
            "Ethernet: Gigabit",
            "Installation: Indoor",
            "Management: Web / supported TP-Link app",
        ],
        order=20,
        seo_title="TP-Link Archer C64 AC1200 Gigabit Router | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-archer-ax12-ax1500-wifi-6-router",
        name="TP-Link Archer AX12 AX1500 Wi-Fi 6 Router",
        brand="TP-Link",
        sku="WL-TPL-ARCHER-AX12",
        model="Archer AX12",
        short="AX1500 TP-Link Wi-Fi 6 router for faster dual-band wireless networking in homes and offices.",
        description=(
            "A modern TP-Link Wi-Fi 6 router for customers who want improved wireless efficiency, "
            "capacity and speed compared with older Wireless N and Wi-Fi 5 routers."
        ),
        features=[
            "Wi-Fi 6 technology",
            "AX1500 wireless class",
            "Dual-band 2.4GHz and 5GHz",
            "Gigabit networking",
            "Suitable for multiple connected devices",
            "Modern TP-Link router platform",
            "Indoor installation",
        ],
        specs=[
            "Wi-Fi standard: Wi-Fi 6 / 802.11ax",
            "Wi-Fi class: AX1500",
            "Bands: 2.4GHz + 5GHz",
            "Ethernet: Gigabit",
            "Installation: Indoor",
        ],
        order=30,
        seo_title="TP-Link Archer AX12 AX1500 Wi-Fi 6 Router | WorldLink",
    ),

    # =========================================================
    # TP-LINK OUTDOOR WIRELESS
    # =========================================================
    product(
        category="networking-wifi",
        slug="tp-link-omada-eap110-outdoor-access-point",
        name="TP-Link Omada EAP110-Outdoor N300 Access Point",
        brand="TP-Link",
        sku="WL-TPL-EAP110-OUT",
        model="EAP110-Outdoor",
        short="300Mbps 2.4GHz Omada outdoor access point with IP65 weatherproof enclosure and Passive PoE.",
        description=(
            "An outdoor TP-Link Omada access point for gardens, compounds, schools, restaurants, "
            "lodges and outdoor business areas. It is designed for outdoor Wi-Fi coverage and "
            "can be centrally managed through the Omada platform."
        ),
        features=[
            "Outdoor Wi-Fi access point",
            "Up to 300Mbps wireless",
            "2×2 MIMO",
            "IP65 weatherproof enclosure",
            "Passive PoE support",
            "Long-range outdoor coverage design",
            "Omada centralized management",
            "Guest network support",
        ],
        specs=[
            "Wi-Fi class: N300",
            "Band: 2.4GHz",
            "Maximum Wi-Fi rate: 300Mbps",
            "Protection: IP65",
            "Power: Passive PoE",
            "Management: Omada SDN / Omada app",
            "Mounting: Outdoor wall / pole",
        ],
        order=40,
        seo_title="TP-Link Omada EAP110-Outdoor Access Point | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-cpe210-24ghz-outdoor-cpe",
        name="TP-Link CPE210 2.4GHz 300Mbps Outdoor CPE",
        brand="TP-Link",
        sku="WL-TPL-CPE210",
        model="CPE210",
        short="2.4GHz 300Mbps outdoor CPE with built-in 9dBi directional antenna for point-to-point and outdoor wireless links.",
        description=(
            "A TP-Link Pharos outdoor wireless unit for point-to-point, point-to-multipoint, "
            "client and outdoor Wi-Fi applications. Its directional antenna makes it useful "
            "for linking buildings and extending networks across open areas."
        ),
        features=[
            "2.4GHz outdoor wireless CPE",
            "Up to 300Mbps",
            "Built-in 9dBi directional MIMO antenna",
            "Long-range outdoor link design",
            "Pharos MAXtream support",
            "AP / Client / Router / WISP modes",
            "Passive PoE",
            "Pharos Control management",
        ],
        specs=[
            "Band: 2.4GHz",
            "Wireless rate: Up to 300Mbps",
            "Antenna: 9dBi directional 2×2 MIMO",
            "Long-range optimization: 5km+ class",
            "Power: Passive PoE",
            "Installation: Outdoor wall / pole",
        ],
        order=50,
        seo_title="TP-Link CPE210 2.4GHz Outdoor CPE | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-cpe510-5ghz-outdoor-cpe",
        name="TP-Link CPE510 5GHz 300Mbps Outdoor CPE",
        brand="TP-Link",
        sku="WL-TPL-CPE510",
        model="CPE510",
        short="5GHz 300Mbps outdoor CPE with built-in 13dBi directional antenna for long-range building and site links.",
        description=(
            "A 5GHz TP-Link Pharos outdoor CPE for longer-distance point-to-point and "
            "point-to-multipoint wireless networking. It is commonly suited to linking "
            "buildings, offices, compounds and remote network points."
        ),
        features=[
            "5GHz outdoor wireless CPE",
            "Up to 300Mbps",
            "Built-in 13dBi directional MIMO antenna",
            "Long-range point-to-point design",
            "Pharos MAXtream support",
            "AP / Client / Router / WISP modes",
            "Passive PoE",
            "Pharos Control management",
        ],
        specs=[
            "Band: 5GHz",
            "Wireless rate: Up to 300Mbps",
            "Antenna: 13dBi directional 2×2 MIMO",
            "Long-range optimization: 15km+ class",
            "Power: Passive PoE",
            "Installation: Outdoor wall / pole",
        ],
        order=60,
        seo_title="TP-Link CPE510 5GHz Outdoor CPE | WorldLink",
    ),

    # =========================================================
    # TP-LINK SWITCHES
    # =========================================================
    product(
        category="networking-wifi",
        slug="tp-link-tl-sf1005d-5-port-fast-ethernet-switch",
        name="TP-Link TL-SF1005D 5-Port Fast Ethernet Switch",
        brand="TP-Link",
        sku="WL-TPL-SF1005D",
        model="TL-SF1005D",
        short="Compact unmanaged 5-port 10/100Mbps TP-Link desktop switch for simple wired network expansion.",
        description=(
            "A small plug-and-play network switch for adding extra Ethernet connections to "
            "routers, computers, printers, DVRs and other 10/100Mbps network equipment."
        ),
        features=[
            "5 Ethernet ports",
            "10/100Mbps Auto-Negotiation",
            "Auto MDI/MDIX",
            "Plug and play",
            "Fanless desktop design",
            "IEEE 802.3x flow control",
        ],
        specs=[
            "Ports: 5 × 10/100Mbps RJ45",
            "Management: Unmanaged",
            "Installation: Desktop",
            "Cooling: Fanless",
            "Configuration: Plug and play",
        ],
        order=70,
        seo_title="TP-Link TL-SF1005D 5-Port Switch | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-tl-sg1005d-5-port-gigabit-switch",
        name="TP-Link TL-SG1005D 5-Port Gigabit Switch",
        brand="TP-Link",
        sku="WL-TPL-SG1005D",
        model="TL-SG1005D",
        short="5-port Gigabit unmanaged desktop switch for high-speed wired network expansion.",
        description=(
            "A simple Gigabit Ethernet switch for connecting routers, access points, NVRs, "
            "computers, smart TVs and other wired devices at up to Gigabit link speeds."
        ),
        features=[
            "5 Gigabit Ethernet ports",
            "10/100/1000Mbps Auto-Negotiation",
            "Auto MDI/MDIX",
            "Unmanaged plug-and-play operation",
            "Desktop design",
            "Fanless operation",
        ],
        specs=[
            "Ports: 5 × Gigabit RJ45",
            "Speed: 10/100/1000Mbps",
            "Management: Unmanaged",
            "Installation: Desktop",
            "Configuration: Plug and play",
        ],
        order=80,
        seo_title="TP-Link TL-SG1005D 5-Port Gigabit Switch | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-tl-sg105-5-port-gigabit-metal-switch",
        name="TP-Link TL-SG105 5-Port Gigabit Desktop Switch",
        brand="TP-Link",
        sku="WL-TPL-SG105",
        model="TL-SG105",
        short="Compact 5-port Gigabit TP-Link unmanaged switch for home, office and CCTV network installations.",
        description=(
            "A durable small-form-factor Gigabit switch for expanding wired networks where "
            "reliable high-speed Ethernet connections are required."
        ),
        features=[
            "5 Gigabit RJ45 ports",
            "Unmanaged operation",
            "Plug and play",
            "Auto-Negotiation",
            "Auto MDI/MDIX",
            "Desktop / wall-mountable class design",
        ],
        specs=[
            "Ports: 5 × 10/100/1000Mbps RJ45",
            "Management: Unmanaged",
            "Speed: Gigabit Ethernet",
            "Configuration: Plug and play",
        ],
        order=90,
        seo_title="TP-Link TL-SG105 5-Port Gigabit Switch | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-tl-sg108-8-port-gigabit-switch",
        name="TP-Link TL-SG108 8-Port Gigabit Desktop Switch",
        brand="TP-Link",
        sku="WL-TPL-SG108",
        model="TL-SG108",
        short="8-port Gigabit unmanaged TP-Link switch for offices, CCTV networks and larger wired installations.",
        description=(
            "An eight-port Gigabit desktop switch that gives more Ethernet capacity for "
            "computers, NVRs, access points, routers, printers and other wired devices."
        ),
        features=[
            "8 Gigabit Ethernet ports",
            "10/100/1000Mbps Auto-Negotiation",
            "Unmanaged operation",
            "Plug and play",
            "Auto MDI/MDIX",
            "Suitable for office and CCTV networks",
        ],
        specs=[
            "Ports: 8 × Gigabit RJ45",
            "Management: Unmanaged",
            "Speed: 10/100/1000Mbps",
            "Configuration: Plug and play",
        ],
        order=100,
        seo_title="TP-Link TL-SG108 8-Port Gigabit Switch | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="tp-link-ls1005g-5-port-gigabit-switch",
        name="TP-Link LiteWave LS1005G 5-Port Gigabit Switch",
        brand="TP-Link",
        sku="WL-TPL-LS1005G",
        model="LS1005G",
        short="Lightweight 5-port Gigabit unmanaged switch for simple high-speed wired network expansion.",
        description=(
            "A compact TP-Link LiteWave Gigabit switch for home and small-office installations "
            "that need additional Ethernet ports without managed-switch complexity."
        ),
        features=[
            "5 Gigabit RJ45 ports",
            "10/100/1000Mbps",
            "Unmanaged plug-and-play design",
            "Auto MDI/MDIX",
            "Compact desktop form",
            "Fanless operation",
        ],
        specs=[
            "Ports: 5 × 10/100/1000Mbps RJ45",
            "Management: Unmanaged",
            "Installation: Desktop",
            "Configuration: Plug and play",
        ],
        order=110,
        seo_title="TP-Link LiteWave LS1005G Gigabit Switch | WorldLink",
    ),

    # =========================================================
    # CUDY INDOOR ROUTERS
    # =========================================================
    product(
        category="networking-wifi",
        slug="cudy-wr1300-ac1200-gigabit-mesh-router",
        name="Cudy WR1300 AC1200 Gigabit Mesh Wi-Fi Router",
        brand="Cudy",
        sku="WL-CUDY-WR1300",
        model="WR1300 4.0",
        short="AC1200 dual-band Cudy router with five Gigabit Ethernet ports, four antennas, Cudy Mesh and VPN support.",
        description=(
            "A dual-band Cudy Wi-Fi 5 router suitable for homes, offices and internet connections "
            "up to Gigabit-class Ethernet. It includes Cudy Mesh, app management and VPN features."
        ),
        features=[
            "AC1200 dual-band Wi-Fi 5",
            "867Mbps on 5GHz + 300Mbps on 2.4GHz",
            "5 Gigabit Ethernet ports",
            "4 high-gain antennas",
            "Cudy Mesh",
            "VPN server and client",
            "Cudy app and cloud control",
            "Up to 50 connected devices class",
        ],
        specs=[
            "Wi-Fi class: AC1200",
            "5GHz: Up to 867Mbps",
            "2.4GHz: Up to 300Mbps",
            "Ethernet: 5 × Gigabit ports",
            "Antennas: 4 fixed",
            "Installation: Indoor",
        ],
        order=120,
        seo_title="Cudy WR1300 AC1200 Gigabit Mesh Router | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="cudy-wr3000-ax3000-wifi-6-router",
        name="Cudy WR3000 AX3000 Wi-Fi 6 Router",
        brand="Cudy",
        sku="WL-CUDY-WR3000",
        model="WR3000 1.0",
        short="AX3000 dual-band Cudy Wi-Fi 6 router with Gigabit ports, Cudy Mesh, VPN and support for many connected devices.",
        description=(
            "A high-performance Cudy Wi-Fi 6 router for homes and offices that need faster "
            "wireless networking, lower latency and capacity for many devices."
        ),
        features=[
            "AX3000 Wi-Fi 6",
            "2402Mbps on 5GHz + 574Mbps on 2.4GHz",
            "4 Gigabit Ethernet ports",
            "1.3GHz dual-core CPU",
            "Cudy Mesh",
            "VPN server and client",
            "Cudy app and cloud control",
            "Up to 200 connected devices class",
        ],
        specs=[
            "Wi-Fi standard: Wi-Fi 6",
            "Wi-Fi class: AX3000",
            "5GHz: Up to 2402Mbps",
            "2.4GHz: Up to 574Mbps",
            "Ethernet: 4 × Gigabit",
            "CPU: 1.3GHz dual-core",
            "Installation: Indoor",
        ],
        order=130,
        seo_title="Cudy WR3000 AX3000 Wi-Fi 6 Router | WorldLink",
    ),

    # =========================================================
    # CUDY OUTDOOR ACCESS POINTS
    # =========================================================
    product(
        category="networking-wifi",
        slug="cudy-ap1200-outdoor-ac1200-access-point",
        name="Cudy AP1200 Outdoor AC1200 Access Point",
        brand="Cudy",
        sku="WL-CUDY-AP1200-OUT",
        model="AP1200 Outdoor 1.0",
        short="Indoor/outdoor AC1200 access point with IP65 enclosure, Passive PoE and AP/Router/Repeater/WISP modes.",
        description=(
            "A flexible Cudy outdoor access point for homes, farms, gardens, compounds, "
            "parking areas and small outdoor Wi-Fi projects."
        ),
        features=[
            "AC1200 dual-band Wi-Fi 5",
            "867Mbps + 300Mbps wireless",
            "IP65 outdoor enclosure",
            "24V Passive PoE",
            "AP / Router / Repeater / WISP / Client modes",
            "Pole and wall installation",
            "Up to 30 connected devices class",
        ],
        specs=[
            "Wi-Fi class: AC1200",
            "5GHz: Up to 867Mbps",
            "2.4GHz: Up to 300Mbps",
            "Ethernet: 1 × Fast Ethernet",
            "Power: 24V Passive PoE",
            "Protection: IP65",
            "Installation: Indoor / outdoor",
        ],
        order=140,
        seo_title="Cudy AP1200 Outdoor AC1200 Access Point | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="cudy-ap1300-outdoor-ac1200-gigabit-access-point",
        name="Cudy AP1300 Outdoor AC1200 Gigabit Access Point",
        brand="Cudy",
        sku="WL-CUDY-AP1300-OUT",
        model="AP1300 Outdoor 1.0",
        short="AC1200 outdoor Cudy access point with Gigabit PoE, IP65 enclosure, Mesh and higher outdoor client capacity.",
        description=(
            "A Gigabit outdoor access point for larger compounds, parks, farms, hospitality "
            "areas and outdoor commercial Wi-Fi installations."
        ),
        features=[
            "AC1200 dual-band Wi-Fi 5",
            "867Mbps + 300Mbps",
            "1 Gigabit PoE Ethernet port",
            "802.3at/af and Passive PoE support",
            "IP65 outdoor enclosure",
            "Cudy Mesh",
            "Up to 100 connected devices class",
            "Multi-AP management",
        ],
        specs=[
            "Wi-Fi class: AC1200",
            "5GHz: Up to 867Mbps",
            "2.4GHz: Up to 300Mbps",
            "Ethernet: 1 × Gigabit PoE",
            "Protection: IP65",
            "Power: 802.3at/af / Passive PoE",
            "Installation: Wall / pole",
        ],
        order=150,
        seo_title="Cudy AP1300 Outdoor AC1200 Gigabit AP | WorldLink",
    ),
    product(
        category="networking-wifi",
        slug="cudy-ap3000-outdoor-ax3000-wifi6-access-point",
        name="Cudy AP3000 Outdoor AX3000 Wi-Fi 6 Access Point",
        brand="Cudy",
        sku="WL-CUDY-AP3000-OUT",
        model="AP3000 Outdoor 1.0",
        short="High-power AX3000 Wi-Fi 6 outdoor access point with Gigabit PoE, IP65 protection and Cudy Mesh.",
        description=(
            "A high-capacity Cudy Wi-Fi 6 outdoor AP for demanding compounds, parks, farms, "
            "parking areas and high-density outdoor networking projects."
        ),
        features=[
            "AX3000 Wi-Fi 6",
            "2402Mbps + 574Mbps wireless",
            "High-power outdoor radio design",
            "Gigabit PoE input",
            "802.3at and Passive PoE",
            "IP65 protection",
            "Cudy Mesh",
            "Up to 200 connected devices class",
        ],
        specs=[
            "Wi-Fi standard: Wi-Fi 6",
            "Wi-Fi class: AX3000",
            "5GHz: Up to 2402Mbps",
            "2.4GHz: Up to 574Mbps",
            "Ethernet: 1 × Gigabit PoE",
            "Protection: IP65",
            "Installation: Wall / pole",
        ],
        order=160,
        seo_title="Cudy AP3000 Outdoor AX3000 Wi-Fi 6 AP | WorldLink",
    ),

    # =========================================================
    # COMPUTER ACCESSORIES
    # =========================================================
    product(
        category="computer-accessories",
        slug="logitech-m185-wireless-mouse",
        name="Logitech M185 Wireless Mouse",
        brand="Logitech",
        sku="WL-LOGI-M185",
        model="M185",
        short="Compact plug-and-play Logitech wireless mouse for laptops, desktops, offices and everyday use.",
        description=(
            "A simple and reliable wireless mouse designed for everyday productivity. "
            "Its compact ambidextrous shape is suitable for laptops, desktops and shared office use."
        ),
        features=[
            "Wireless mouse",
            "USB nano receiver",
            "Compact ambidextrous design",
            "Line-by-line scrolling",
            "Plug-and-play setup",
            "Suitable for laptops and desktops",
        ],
        specs=[
            "Connection: Wireless USB receiver",
            "Buttons: Left / right / middle scroll click",
            "Design: Ambidextrous",
            "Use: Office / home / laptop",
        ],
        order=10,
        seo_title="Logitech M185 Wireless Mouse | WorldLink",
    ),
    product(
        category="computer-accessories",
        slug="logitech-b100-wired-usb-mouse",
        name="Logitech B100 Wired USB Mouse",
        brand="Logitech",
        sku="WL-LOGI-B100",
        model="B100",
        short="Reliable wired USB optical mouse with 1000 DPI tracking and ambidextrous three-button design.",
        description=(
            "A straightforward plug-and-play USB mouse for offices, schools, POS computers "
            "and general desktop use."
        ),
        features=[
            "Wired USB-A connection",
            "Optical tracking",
            "1000 DPI class sensor",
            "3-button design",
            "Scroll wheel",
            "Ambidextrous shape",
            "Plug and play",
        ],
        specs=[
            "Connection: USB-A cable",
            "Tracking: Optical",
            "Resolution: 1000 DPI class",
            "Buttons: 3",
            "Cable length: Approx. 1.8m",
            "Design: Ambidextrous",
        ],
        order=20,
        seo_title="Logitech B100 Wired USB Mouse | WorldLink",
    ),
    product(
        category="computer-accessories",
        slug="logitech-g203-lightsync-gaming-mouse",
        name="Logitech G203 LIGHTSYNC Gaming Mouse",
        brand="Logitech G",
        sku="WL-LOGI-G203",
        model="G203 LIGHTSYNC",
        short="Wired gaming mouse with LIGHTSYNC RGB, six programmable buttons and adjustable sensitivity up to 8000 DPI.",
        description=(
            "A wired Logitech G gaming mouse for gaming setups and users who want programmable "
            "buttons, fast USB response and adjustable sensitivity."
        ),
        features=[
            "LIGHTSYNC RGB lighting",
            "6 programmable buttons",
            "Gaming-grade optical sensor",
            "Adjustable 200–8000 DPI",
            "1000Hz / 1ms USB report rate",
            "Onboard memory",
            "Logitech G HUB support",
        ],
        specs=[
            "Connection: Wired USB",
            "Resolution: 200–8000 DPI",
            "Buttons: 6 programmable",
            "USB report rate: 1000Hz / 1ms",
            "Cable length: Approx. 2.1m",
            "Lighting: LIGHTSYNC RGB",
        ],
        order=30,
        seo_title="Logitech G203 LIGHTSYNC Gaming Mouse | WorldLink",
    ),
    product(
        category="computer-accessories",
        slug="logitech-k120-wired-usb-keyboard",
        name="Logitech K120 Wired USB Keyboard",
        brand="Logitech",
        sku="WL-LOGI-K120",
        model="K120",
        short="Full-size wired USB keyboard with number pad, spill-resistant design and plug-and-play operation.",
        description=(
            "A reliable full-size keyboard for office computers, POS workstations, schools "
            "and everyday desktop use."
        ),
        features=[
            "Full-size keyboard",
            "Integrated number pad",
            "USB wired connection",
            "Plug-and-play operation",
            "Spill-resistant design",
            "Adjustable tilt legs",
        ],
        specs=[
            "Connection: Wired USB",
            "Layout: Full size",
            "Number pad: Yes",
            "Use: Office / home / POS",
        ],
        order=40,
        seo_title="Logitech K120 Wired USB Keyboard | WorldLink",
    ),
    product(
        category="computer-accessories",
        slug="logitech-mk120-wired-keyboard-mouse-combo",
        name="Logitech MK120 Wired Keyboard & Mouse Combo",
        brand="Logitech",
        sku="WL-LOGI-MK120",
        model="MK120",
        short="Simple plug-and-play wired USB keyboard and mouse combination for office and everyday computer use.",
        description=(
            "A practical Logitech wired keyboard and mouse set for desktop computers, offices, "
            "schools, POS systems and shared workstations."
        ),
        features=[
            "Wired keyboard and mouse set",
            "USB plug-and-play connection",
            "Full-size keyboard",
            "Numeric keypad",
            "Optical wired mouse",
            "Suitable for office workstations",
        ],
        specs=[
            "Connection: Wired USB",
            "Keyboard: Full size with number pad",
            "Mouse: Optical wired mouse",
            "Use: Office / school / POS / home",
        ],
        order=50,
        seo_title="Logitech MK120 Wired Keyboard and Mouse Combo | WorldLink",
    ),

    # =========================================================
    # GPS TRACKING
    # =========================================================
    product(
        category="gps-tracking",
        slug="teltonika-fmb920-2g-gps-vehicle-tracker",
        name="Teltonika FMB920 2G GPS Vehicle Tracker",
        brand="Teltonika",
        sku="WL-TEL-FMB920",
        model="FMB920",
        short="Compact 2G GNSS vehicle tracker with Bluetooth LE, backup battery and digital/analogue I/O for fleet tracking.",
        description=(
            "A compact Teltonika tracker for basic vehicle tracking and fleet telematics. "
            "It combines GNSS positioning, 2G cellular connectivity, Bluetooth LE and an "
            "internal backup battery in a slim housing."
        ),
        features=[
            "2G GSM/GPRS connectivity",
            "GNSS positioning",
            "GPS / GLONASS / Galileo / BeiDou support",
            "Bluetooth LE",
            "Internal backup battery",
            "Digital input and digital output",
            "Analogue input",
            "Accelerometer-based tracking scenarios",
            "Compact 12mm-high housing",
        ],
        specs=[
            "Cellular technology: 2G GSM/GPRS",
            "GNSS: GPS / GLONASS / Galileo / BeiDou and more",
            "Input voltage: 6–30V DC",
            "Backup battery: Internal Li-ion",
            "Bluetooth: 4.0 + LE",
            "Digital inputs: 1",
            "Digital outputs: 1",
            "Analogue inputs: 1",
        ],
        order=10,
        seo_title="Teltonika FMB920 2G GPS Vehicle Tracker | WorldLink",
    ),
    product(
        category="gps-tracking",
        slug="teltonika-fmc920-4g-gps-vehicle-tracker",
        name="Teltonika FMC920 4G GPS Vehicle Tracker",
        brand="Teltonika",
        sku="WL-TEL-FMC920",
        model="FMC920",
        short="Compact 4G LTE Cat 1 GNSS vehicle tracker with 2G fallback, Bluetooth and internal backup battery.",
        description=(
            "A compact Teltonika 4G tracker for modern vehicle tracking and fleet applications. "
            "It uses LTE Cat 1 connectivity with 2G fallback and includes GNSS, Bluetooth, "
            "I/O and an internal backup battery."
        ),
        features=[
            "4G LTE Cat 1 connectivity",
            "2G fallback support",
            "GNSS vehicle positioning",
            "Bluetooth connectivity",
            "Internal backup battery",
            "Digital and analogue I/O",
            "Accelerometer",
            "Compact vehicle installation design",
        ],
        specs=[
            "Cellular technology: 4G LTE Cat 1 + 2G fallback",
            "GNSS: Integrated receiver",
            "Bluetooth: Supported",
            "Backup battery: Internal rechargeable battery",
            "Digital input: Supported",
            "Digital output: Supported",
            "Analogue input: Supported",
        ],
        order=20,
        seo_title="Teltonika FMC920 4G GPS Vehicle Tracker | WorldLink",
    ),

    # =========================================================
    # GENERIC CCTV POWER & CABLING ACCESSORIES
    # These are inventory templates. Verify the actual brand/label
    # before publishing final electrical specifications.
    # =========================================================
    product(
        category="cabling-accessories",
        slug="cctv-12v-2a-dc-power-adapter",
        name="CCTV 12V 2A DC Power Adapter",
        brand="Generic",
        sku="WL-PSU-12V-2A",
        model="12V-2A",
        short="Compact 12V DC 2A power adapter for compatible CCTV cameras, routers and low-voltage equipment.",
        description=(
            "A general 12V DC power adapter template for compatible low-voltage equipment. "
            "Confirm connector polarity, plug size and device current requirement before sale."
        ),
        features=[
            "12V DC output",
            "2A current rating class",
            "Compact adapter format",
            "For compatible low-voltage devices",
        ],
        specs=[
            "Output voltage: 12V DC",
            "Output current: 2A class",
            "Connector: Verify actual stock",
            "Polarity: Verify actual stock",
        ],
        order=30,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-12v-5a-switching-power-supply",
        name="CCTV 12V 5A Switching Power Supply",
        brand="Generic",
        sku="WL-PSU-12V-5A",
        model="12V-5A",
        short="12V DC 5A switching power supply for compatible CCTV and low-voltage installations.",
        description="General 12V 5A switching power supply template for CCTV installation stock.",
        features=["12V DC output", "5A current class", "Switching power supply", "CCTV installation use"],
        specs=["Output voltage: 12V DC", "Output current: 5A class", "Input: Verify actual stock label"],
        order=40,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-12v-10a-switching-power-supply",
        name="CCTV 12V 10A Switching Power Supply",
        brand="Generic",
        sku="WL-PSU-12V-10A",
        model="12V-10A",
        short="12V DC 10A switching power supply for multi-camera CCTV and compatible low-voltage installations.",
        description="General 12V 10A CCTV switching power supply template. Confirm actual enclosure and terminal layout before publishing images.",
        features=["12V DC output", "10A current class", "Multi-camera power applications", "Switching power design"],
        specs=["Output voltage: 12V DC", "Output current: 10A class", "Input: Verify actual stock label"],
        order=50,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-12v-20a-switching-power-supply",
        name="CCTV 12V 20A Switching Power Supply",
        brand="Generic",
        sku="WL-PSU-12V-20A",
        model="12V-20A",
        short="Higher-capacity 12V DC 20A switching power supply for compatible CCTV and low-voltage systems.",
        description="General 12V 20A CCTV power supply template for larger low-voltage installations.",
        features=["12V DC output", "20A current class", "High-capacity CCTV power", "Switching power design"],
        specs=["Output voltage: 12V DC", "Output current: 20A class", "Input: Verify actual stock label"],
        order=60,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-12v-30a-switching-power-supply",
        name="CCTV 12V 30A Switching Power Supply",
        brand="Generic",
        sku="WL-PSU-12V-30A",
        model="12V-30A",
        short="High-capacity 12V DC 30A switching power supply for compatible multi-device CCTV installations.",
        description="General 12V 30A CCTV switching power supply template for larger installations.",
        features=["12V DC output", "30A current class", "High-capacity multi-device power", "Switching power design"],
        specs=["Output voltage: 12V DC", "Output current: 30A class", "Input: Verify actual stock label"],
        order=70,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-9-channel-12v-power-distribution-box",
        name="CCTV 9-Channel 12V Power Distribution Box",
        brand="Generic",
        sku="WL-CCTV-PDB-9CH",
        model="9CH-12V-PDB",
        short="Multi-output 12V CCTV power distribution box for powering several compatible cameras from one enclosure.",
        description=(
            "A general nine-output CCTV power distribution box template. Confirm the total "
            "amp rating, fuse type and terminal arrangement from the actual unit before sale."
        ),
        features=[
            "9 CCTV power outputs",
            "Centralized camera power distribution",
            "Enclosed installation format",
            "Individual-output protection depending on stock model",
        ],
        specs=[
            "Outputs: 9 channels",
            "Output voltage: 12V DC class",
            "Total current: Verify actual stock",
            "Protection: Verify actual stock",
        ],
        order=80,
    ),
    product(
        category="cabling-accessories",
        slug="cctv-18-channel-12v-power-distribution-box",
        name="CCTV 18-Channel 12V Power Distribution Box",
        brand="Generic",
        sku="WL-CCTV-PDB-18CH",
        model="18CH-12V-PDB",
        short="Large multi-output 12V CCTV power distribution box for centralized camera power installations.",
        description=(
            "A general eighteen-output CCTV power distribution box template for larger analogue "
            "camera installations. Confirm actual total current and protection ratings from stock."
        ),
        features=[
            "18 CCTV power outputs",
            "Centralized camera power",
            "Metal enclosure class",
            "Designed for larger CCTV installations",
        ],
        specs=[
            "Outputs: 18 channels",
            "Output voltage: 12V DC class",
            "Total current: Verify actual stock",
            "Protection: Verify actual stock",
        ],
        order=90,
    ),
    product(
        category="cabling-accessories",
        slug="cat6-rj45-connectors-100-pack",
        name="CAT6 RJ45 Network Connectors - 100 Pack",
        brand="Generic",
        sku="WL-CAT6-RJ45-100",
        model="CAT6-RJ45-100",
        short="RJ45 modular connectors for terminating compatible CAT6 Ethernet cable.",
        description="General CAT6 RJ45 connector stock item for network installation and patch-cable termination.",
        features=["RJ45 modular plugs", "CAT6 installation use", "For 8-core Ethernet cable", "Bulk installer pack"],
        specs=["Connector type: RJ45 / 8P8C", "Cable category: CAT6 compatible", "Pack size: 100 pieces"],
        order=100,
    ),
    product(
        category="cabling-accessories",
        slug="cat6-ethernet-patch-cord-1m",
        name="CAT6 Ethernet Patch Cord 1m",
        brand="Generic",
        sku="WL-CAT6-PATCH-1M",
        model="CAT6-1M",
        short="1-metre CAT6 Ethernet patch cable for routers, switches, computers, NVRs and network devices.",
        description="Short CAT6 patch lead for patch panels, routers, switches and device connections.",
        features=["CAT6 Ethernet patch cable", "RJ45 connectors", "Ready-made cable", "Suitable for short network links"],
        specs=["Length: 1m", "Category: CAT6", "Connectors: RJ45 to RJ45"],
        order=110,
    ),
    product(
        category="cabling-accessories",
        slug="cat6-ethernet-patch-cord-3m",
        name="CAT6 Ethernet Patch Cord 3m",
        brand="Generic",
        sku="WL-CAT6-PATCH-3M",
        model="CAT6-3M",
        short="3-metre CAT6 Ethernet patch cable for network equipment, computers, NVRs and access points.",
        description="Three-metre CAT6 patch lead for general network device connections.",
        features=["CAT6 Ethernet patch cable", "RJ45 connectors", "Ready-made cable", "Home and office networking"],
        specs=["Length: 3m", "Category: CAT6", "Connectors: RJ45 to RJ45"],
        order=120,
    ),
]


CONTENT_FIELDS = (
    "category",
    "name",
    "brand",
    "sku",
    "model_number",
    "short_description",
    "description",
    "key_features",
    "specifications",
    "order",
    "seo_title",
    "seo_description",
    "is_active",
)


class Command(BaseCommand):
    help = (
        "Seed WorldLink hardware inventory with verified model data while "
        "preserving prices, old prices, images, stock status and featured flags."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be created/updated, then roll back the database transaction.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        category_map = {}
        categories_created = 0
        categories_updated = 0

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
            category_map[item["slug"]] = category

            if created:
                categories_created += 1
            else:
                categories_updated += 1

        created_count = 0
        updated_count = 0
        unchanged_count = 0

        for item in PRODUCTS:
            category = category_map[item["category"]]

            defaults = {
                "category": category,
                "name": item["name"],
                "brand": item["brand"],
                "sku": item["sku"],
                "model_number": item["model_number"],
                "short_description": item["short_description"],
                "description": item["description"],
                "key_features": item["key_features"],
                "specifications": item["specifications"],
                "order": item["order"],
                "seo_title": item["seo_title"],
                "seo_description": item["seo_description"],
                "is_active": True,

                # Only applied when a product is first created.
                # Admin can then enter the real WorldLink price and stock state.
                "price_mode": CatalogProduct.PriceMode.CONTACT,
                "price": None,
                "old_price": None,
                "availability": CatalogProduct.Availability.ORDER,
                "is_featured": False,
                "is_new": False,
                "alt_text": (
                    f"{item['brand']} {item['model_number']} {item['name']}"
                )[:180],
            }

            existing = CatalogProduct.objects.filter(
                slug=item["slug"]
            ).first()

            if existing is None:
                CatalogProduct.objects.create(
                    slug=item["slug"],
                    **defaults,
                )
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"Created: {item['name']}")
                )
                continue

            changed_fields = []

            content_values = {
                "category": category,
                "name": item["name"],
                "brand": item["brand"],
                "sku": item["sku"],
                "model_number": item["model_number"],
                "short_description": item["short_description"],
                "description": item["description"],
                "key_features": item["key_features"],
                "specifications": item["specifications"],
                "order": item["order"],
                "seo_title": item["seo_title"],
                "seo_description": item["seo_description"],
                "is_active": True,
            }

            for field, value in content_values.items():
                current = getattr(existing, field)

                if field == "category":
                    if existing.category_id != value.id:
                        existing.category = value
                        changed_fields.append("category")
                    continue

                if current != value:
                    setattr(existing, field, value)
                    changed_fields.append(field)

            # Preserve user-managed commercial/media fields:
            # price_mode, price, old_price, availability,
            # primary_image, alt_text, is_featured, is_new.

            if changed_fields:
                existing.save(
                    update_fields=changed_fields + ["updated_at"]
                )
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f"Updated: {item['name']}")
                )
            else:
                unchanged_count += 1
                self.stdout.write(f"Unchanged: {item['name']}")

        self.stdout.write("")
        self.stdout.write(
            f"Categories: {categories_created} created, "
            f"{categories_updated} updated"
        )
        self.stdout.write(
            f"Products: {created_count} created, "
            f"{updated_count} updated, "
            f"{unchanged_count} unchanged"
        )

        if dry_run:
            transaction.set_rollback(True)
            self.stdout.write(
                self.style.WARNING(
                    "DRY RUN complete. Database changes were rolled back."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "WorldLink inventory seed completed. "
                    "Add your prices and images in Django admin."
                )
            )
