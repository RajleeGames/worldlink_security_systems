"""Local buying guides: distinct practical content, not town-name duplicates."""

LOCAL_SERVICES = {
    "cctv-installation-moshi": {
        "title": "CCTV installation in Moshi",
        "category": "Security & surveillance",
        "intro": "Plan a CCTV system for your home, shop, office or institution in Moshi and Kilimanjaro. WorldLink supplies, installs and configures surveillance equipment, including Dahua and Hikvision systems.",
        "sections": [
            ("Choose the right camera system", "An existing coaxial installation may suit HDCVI cameras and a compatible DVR. New installations can also use IP cameras and PoE switches with an NVR. We assess existing cabling, camera positions, night visibility and recording requirements before recommending equipment."),
            ("Recording and phone viewing", "Storage depends on camera count, resolution, recording schedule and retention needs. Remote viewing requires a suitable internet connection and secure account setup. Local recording can continue without internet when the recorder, cameras and power supply are operational."),
            ("Prepare for a site assessment", "Share the property type, approximate camera count, indoor and outdoor areas, existing equipment and desired recording period. We can then confirm cable routes, installation materials and a suitable quotation."),
        ],
        "questions": [("Can I keep my existing cameras?", "Often, provided the recorder and camera technology are compatible. Send the model numbers before purchasing replacements."), ("Can cameras work without Wi-Fi?", "Yes. Wired systems can record locally without internet. Remote viewing normally requires a working internet connection.")],
        "brand_slugs": ["dahua", "hikvision"],
        "filter": "security",
    },
    "electric-fence-moshi": {
        "title": "Electric fence installation in Moshi",
        "category": "Perimeter protection",
        "intro": "Protect residential and commercial boundaries with a professionally assessed electric fence and related alarm systems in Moshi, Kilimanjaro.",
        "sections": [
            ("Assess the boundary", "A quotation depends on perimeter length, existing wall condition, gate openings, nearby vegetation and the required protection level. A site visit helps determine suitable posts, insulators and equipment."),
            ("Safety and system design", "The installation should use equipment designed for security fencing, appropriate earthing and warning signs. We assess access points and the environment before selecting a system. Do not connect fence wires directly to mains power."),
            ("Maintenance and fault reporting", "Vegetation, damaged insulators and physical impacts can affect a fence. Arrange periodic inspections and report recurring alarms or physical damage to a qualified technician. Keep people away from damaged fencing until assessed."),
        ],
        "questions": [("Can an electric fence be added to an existing wall?", "It depends on the wall, access points and the site's safety requirements. An assessment is needed."), ("What information is needed for a quote?", "Approximate perimeter length, wall photographs and the property location help us plan the assessment.")],
        "brand_slugs": [],
        "filter": "security",
    },
    "networking-moshi": {
        "title": "Networking and Wi-Fi installation in Moshi",
        "category": "Network infrastructure",
        "intro": "WorldLink designs and supports wired and wireless networks for businesses, schools, hotels and homes in Moshi, Kilimanjaro. Discuss structured cabling, fibre, routers and managed Wi-Fi with our team.",
        "sections": [
            ("Plan for the building and devices", "Coverage depends on building materials, floors, users and equipment. A site assessment identifies where wired links and access points are appropriate, rather than relying on a single router for every area."),
            ("Structured cabling and fibre", "Choose copper or fibre based on distance, environment and bandwidth needs. Labelling, testing and a network layout make future maintenance easier. Existing equipment can be assessed for compatibility."),
            ("Managed networks and support", "Businesses may need separate staff and guest networks, bandwidth controls and secure administration. WorldLink can discuss MikroTik and Cisco equipment, supported access points and hotspot management based on your requirements."),
        ],
        "questions": [("Do I need a new internet subscription?", "Not necessarily. We can assess the existing internet connection; the ISP service and internal network are separate."), ("Can you extend Wi-Fi to another building?", "Depending on distance, line of sight and cabling options, a suitable fibre or wireless link may be possible.")],
        "brand_slugs": ["mikrotik", "cisco"],
        "filter": "networking",
    },
    "gps-tracking-tanzania": {
        "title": "GPS vehicle tracking in Tanzania",
        "category": "Fleet monitoring & telematics",
        "intro": "Monitor company vehicles and fleet operations with GPS tracking equipment and configuration from WorldLink Security Systems, based in Moshi, Tanzania.",
        "sections": [
            ("Select the right tracking solution", "Requirements differ for private cars, delivery fleets and heavy vehicles. Vehicle type, power supply, reporting frequency and the required tracking platform affect equipment selection. We can discuss Navtelecom devices and compatible configurations."),
            ("Connectivity and reporting", "GPS position and data transmission are different functions. A tracking device may require mobile data coverage and an active service plan to send updates to the monitoring platform. Ask about coverage, history retention and recurring charges before purchase."),
            ("Fleet installation and responsible use", "Arrange installation with the vehicle owner's permission. Fleet operators should define authorised access, inform drivers as required and handle location records responsibly. Share the vehicle count and required reports when requesting a quotation."),
        ],
        "questions": [("Can I track several vehicles from one account?", "This depends on the selected platform and plan. Tell us the fleet size so we can recommend the appropriate setup."), ("Will tracking work everywhere?", "Live updates depend on satellite reception, device operation and mobile network coverage; continuous live tracking cannot be guaranteed in every location.")],
        "brand_slugs": ["navtelecom"],
        "filter": "automation",
    },
}
