from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import FAQ, Partner, SiteSettings, TeamMember, Testimonial
from insights.models import InsightCategory, InsightPost


class Command(BaseCommand):
    help = "Seed WorldLink website content without creating duplicate records."

    @transaction.atomic
    def handle(self, *args, **options):
        self.seed_site_settings()
        self.seed_partners()
        self.seed_team_drafts()
        self.seed_testimonial_drafts()
        self.seed_faqs()
        self.seed_insights()

        self.stdout.write(
            self.style.SUCCESS(
                "WorldLink content seeded successfully. "
                "Add images in admin and activate only verified team members "
                "and real testimonials."
            )
        )

    def seed_site_settings(self):
        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                "company_name": "WorldLink Security Systems",
                "tagline": "Linking security to every corner",
                "short_description": (
                    "Professional security, networking, communication and "
                    "software solutions for homes, businesses and institutions."
                ),
                "primary_phone": "0780 850 748",
                "secondary_phone": "0754 209 615",
                "whatsapp_number": "255780850748",
                "email": "info@worldlinksecurity.co.tz",
                "address": "Moshi, Kilimanjaro, Tanzania",
                "working_hours": "Monday-Saturday, 08:00-18:00",
            },
        )
        self.stdout.write("- Site settings ready")

    def seed_partners(self):
        partners = [
            {
                "name": "Dahua Technology",
                "partner_type": "technology",
                "short_note": "Video surveillance and security technology.",
                "order": 1,
            },
            {
                "name": "Hikvision",
                "partner_type": "technology",
                "short_note": "Video surveillance and access-control technology.",
                "order": 2,
            },
            {
                "name": "ZKTeco",
                "partner_type": "technology",
                "short_note": "Biometric attendance and access-control technology.",
                "order": 3,
            },
            {
                "name": "MikroTik",
                "partner_type": "infrastructure",
                "short_note": "Routing, switching and network management technology.",
                "order": 4,
            },
            {
                "name": "Ubiquiti",
                "partner_type": "infrastructure",
                "short_note": "Wireless networking and point-to-point connectivity.",
                "order": 5,
            },
            {
                "name": "Cisco",
                "partner_type": "infrastructure",
                "short_note": "Enterprise networking and communication infrastructure.",
                "order": 6,
            },
            {
                "name": "Django",
                "partner_type": "software",
                "short_note": "Backend framework used for secure business applications.",
                "order": 7,
            },
            {
                "name": "PostgreSQL",
                "partner_type": "software",
                "short_note": "Reliable database technology for business systems.",
                "order": 8,
            },
        ]

        for item in partners:
            Partner.objects.update_or_create(
                name=item["name"],
                defaults={
                    "partner_type": item["partner_type"],
                    "short_note": item["short_note"],
                    "logo_alt_text": item["name"],
                    "website_url": "",
                    "order": item["order"],
                    "is_featured": True,
                    "is_active": True,
                },
            )

        self.stdout.write(f"- {len(partners)} technology entries ready")

    def seed_team_drafts(self):
        team_drafts = [
            {
                "full_name": "Miraji Ally Miraji",
                "role": "Founder and Technical Lead",
                "short_bio": (
                    "Leads WorldLink projects across security systems, "
                    "networking, software development and technical support."
                ),
                "order": 1,
            },
            {
                "full_name": "Replace with team member two",
                "role": "Security Systems Technician",
                "short_bio": (
                    "Replace this draft with the real team member's name, role "
                    "and approved biography before activating it."
                ),
                "order": 2,
            },
            {
                "full_name": "Replace with team member three",
                "role": "Network Engineer",
                "short_bio": (
                    "Replace this draft with the real team member's name, role "
                    "and approved biography before activating it."
                ),
                "order": 3,
            },
            {
                "full_name": "Replace with team member four",
                "role": "Software Developer",
                "short_bio": (
                    "Replace this draft with the real team member's name, role "
                    "and approved biography before activating it."
                ),
                "order": 4,
            },
        ]

        for item in team_drafts:
            TeamMember.objects.update_or_create(
                full_name=item["full_name"],
                defaults={
                    "role": item["role"],
                    "short_bio": item["short_bio"],
                    "photo_alt_text": item["full_name"],
                    "email": "",
                    "phone": "",
                    "linkedin_url": "",
                    "order": item["order"],
                    "is_featured": True,
                    "is_active": False,
                },
            )

        self.stdout.write(
            f"- {len(team_drafts)} team drafts ready (inactive for safety)"
        )

    def seed_testimonial_drafts(self):
        testimonials = [
            {
                "client_name": "Replace with real client one",
                "client_position": "Business owner",
                "company_name": "Replace with real company",
                "project_type": "CCTV and surveillance",
                "quote": (
                    "Replace this draft with the client's exact approved feedback "
                    "before activating the testimonial."
                ),
                "order": 1,
            },
            {
                "client_name": "Replace with real client two",
                "client_position": "Administrator",
                "company_name": "Replace with real organisation",
                "project_type": "Networking infrastructure",
                "quote": (
                    "Replace this draft with the client's exact approved feedback "
                    "before activating the testimonial."
                ),
                "order": 2,
            },
            {
                "client_name": "Replace with real client three",
                "client_position": "Manager",
                "company_name": "Replace with real business",
                "project_type": "Business software",
                "quote": (
                    "Replace this draft with the client's exact approved feedback "
                    "before activating the testimonial."
                ),
                "order": 3,
            },
        ]

        for item in testimonials:
            Testimonial.objects.update_or_create(
                client_name=item["client_name"],
                defaults={
                    "client_position": item["client_position"],
                    "company_name": item["company_name"],
                    "project_type": item["project_type"],
                    "quote": item["quote"],
                    "rating": 5,
                    "order": item["order"],
                    "is_featured": True,
                    "is_active": False,
                },
            )

        self.stdout.write(
            f"- {len(testimonials)} testimonial drafts ready (inactive for safety)"
        )

    def seed_faqs(self):
        featured_questions = {
            "Do you provide a site assessment before installation?",
            "How can I request a quotation from WorldLink?",
            "Can I view my CCTV cameras remotely from my phone?",
            "Will CCTV cameras continue recording when the internet is unavailable?",
            "Can WorldLink install a complete office network?",
            "Can WorldLink software operate offline?",
            "Do you provide maintenance after installation?",
        }

        faqs = [
            {
                "category": "general",
                "question": "Do you provide a site assessment before installation?",
                "answer": (
                    "Yes. WorldLink can assess the site before preparing the final "
                    "solution and quotation. During the assessment, our team studies "
                    "the property layout, security risks, network requirements, "
                    "available power, cable routes and the customer's daily operations.\n\n"
                    "The assessment helps us recommend suitable equipment, installation "
                    "positions and future expansion options."
                ),
                "order": 1,
            },
            {
                "category": "general",
                "question": "How can I request a quotation from WorldLink?",
                "answer": (
                    "You can request a quotation through our website contact form, "
                    "telephone, email or WhatsApp.\n\n"
                    "Provide your location, the service required and a short description "
                    "of the project. For larger installations, we may arrange a site "
                    "assessment before preparing the final quotation."
                ),
                "order": 2,
            },
            {
                "category": "general",
                "question": "Which locations does WorldLink serve?",
                "answer": (
                    "WorldLink is based in Moshi, Kilimanjaro, and provides services "
                    "to homes, businesses and institutions in different parts of "
                    "Tanzania.\n\n"
                    "Project availability depends on the service, installation size "
                    "and location. Contact our team with your location so we can confirm "
                    "the available installation and support arrangements."
                ),
                "order": 3,
            },
            {
                "category": "general",
                "question": "How long does an installation normally take?",
                "answer": (
                    "The project duration depends on the size of the site, number of "
                    "devices, cable routes, system complexity and equipment availability.\n\n"
                    "A small CCTV or network installation may be completed within one or "
                    "two days, while larger multi-building or software projects may require "
                    "several days or weeks. The expected schedule is included in the project "
                    "plan or quotation."
                ),
                "order": 4,
            },
            {
                "category": "security",
                "question": "Can I view my CCTV cameras remotely from my phone?",
                "answer": (
                    "Yes. Compatible CCTV systems can be configured for secure remote "
                    "viewing from a smartphone, tablet or computer.\n\n"
                    "Remote access normally requires an internet connection at the "
                    "installation site and on the viewing device. WorldLink configures "
                    "the application and shows authorized users how to access live video "
                    "and recorded footage."
                ),
                "order": 5,
            },
            {
                "category": "security",
                "question": "Will CCTV cameras continue recording when the internet is unavailable?",
                "answer": (
                    "Yes. When the system uses a local recorder and storage drive, it can "
                    "continue recording even when the internet connection is unavailable.\n\n"
                    "The internet is mainly required for remote viewing, notifications and "
                    "some cloud features. Recording may stop during a power failure unless "
                    "the system has suitable backup power."
                ),
                "order": 6,
            },
            {
                "category": "security",
                "question": "Can WorldLink repair or upgrade an existing CCTV system?",
                "answer": (
                    "Yes. We can inspect an existing installation and test cameras, "
                    "recorders, storage, power supplies, connectors, cabling and network "
                    "settings.\n\n"
                    "Depending on the condition and compatibility of the equipment, we may "
                    "repair the existing system, replace damaged components or recommend "
                    "an upgrade."
                ),
                "order": 7,
            },
            {
                "category": "security",
                "question": "How long can CCTV footage be stored?",
                "answer": (
                    "The storage period depends on the number of cameras, recording quality, "
                    "frame rate, recording schedule and storage capacity.\n\n"
                    "A larger surveillance hard drive generally keeps footage for a longer "
                    "period. WorldLink can estimate the required storage based on the "
                    "customer's preferred recording duration."
                ),
                "order": 8,
            },
            {
                "category": "security",
                "question": "Can one biometric system manage both door access and staff attendance?",
                "answer": (
                    "Yes. Some biometric systems can control access to selected doors while "
                    "also recording staff arrival and departure times.\n\n"
                    "The available functions depend on the device, software and installation "
                    "design. WorldLink configures user permissions, schedules and attendance "
                    "reports according to the organization's requirements."
                ),
                "order": 9,
            },
            {
                "category": "networking",
                "question": "Can WorldLink install a complete office network?",
                "answer": (
                    "Yes. We design and install structured networks for offices, schools, "
                    "hotels, shops, warehouses and institutions.\n\n"
                    "A complete installation may include network cabling, fibre links, "
                    "routers, switches, wireless access points, network cabinets, data "
                    "outlets, cable testing and device configuration."
                ),
                "order": 10,
            },
            {
                "category": "networking",
                "question": "Can you improve weak or unstable Wi-Fi coverage?",
                "answer": (
                    "Yes. Our team can assess the building layout, internet connection, "
                    "router position, connected users and areas with weak coverage.\n\n"
                    "We may recommend relocating equipment, adding professional access "
                    "points, installing network cables or redesigning the wireless network "
                    "to improve coverage and reliability."
                ),
                "order": 11,
            },
            {
                "category": "networking",
                "question": "Do you install fibre-optic connections between buildings?",
                "answer": (
                    "Yes. WorldLink can install fibre-optic links between offices, buildings, "
                    "departments and other suitable locations.\n\n"
                    "The work may include route assessment, fibre cable installation, "
                    "termination, testing, network equipment configuration and documentation."
                ),
                "order": 12,
            },
            {
                "category": "software",
                "question": "Can WorldLink develop software for a specific business process?",
                "answer": (
                    "Yes. We develop custom systems for organizations whose requirements "
                    "are not fully handled by standard software.\n\n"
                    "We first study the current workflow, users, departments, reports and "
                    "operational challenges. The system is then planned and developed around "
                    "the organization's actual requirements."
                ),
                "order": 13,
            },
            {
                "category": "software",
                "question": "Can WorldLink software operate offline?",
                "answer": (
                    "Some WorldLink systems can be configured for online, local-network, "
                    "offline or hybrid operation.\n\n"
                    "The suitable setup depends on the business location, internet reliability, "
                    "number of branches, devices and synchronization requirements. The deployment "
                    "option is agreed during the project-planning stage."
                ),
                "order": 14,
            },
            {
                "category": "software",
                "question": "Can my existing business data be moved into the new system?",
                "answer": (
                    "Yes, when the existing records are available in a usable format. WorldLink "
                    "can review product lists, customer records, stock balances and other important "
                    "information before migration.\n\n"
                    "The data may need to be cleaned and verified before it is imported into the "
                    "new system."
                ),
                "order": 15,
            },
            {
                "category": "support",
                "question": "Do you train users after installation?",
                "answer": (
                    "Yes. User training is an important part of system handover.\n\n"
                    "We explain how to operate the installed equipment or software, access important "
                    "functions, review reports and perform basic daily checks. The level of training "
                    "depends on the project and user responsibilities."
                ),
                "order": 16,
            },
            {
                "category": "support",
                "question": "Do you provide maintenance after installation?",
                "answer": (
                    "Yes. WorldLink provides technical support, preventive maintenance, repairs, "
                    "system checks and upgrades according to the agreed service arrangement.\n\n"
                    "Maintenance can help identify damaged cables, storage problems, weak connections, "
                    "power issues, outdated software and equipment faults before they cause a complete "
                    "system failure."
                ),
                "order": 17,
            },
            {
                "category": "support",
                "question": "Do your installations include a warranty?",
                "answer": (
                    "Warranty terms depend on the equipment, supplier conditions, installation type "
                    "and project agreement.\n\n"
                    "The applicable warranty and support information is stated in the quotation, invoice "
                    "or project handover documents. Damage caused by misuse, electrical problems, unauthorized "
                    "modification or environmental conditions may not be covered."
                ),
                "order": 18,
            },
        ]

        for item in faqs:
            FAQ.objects.update_or_create(
                question=item["question"],
                defaults={
                    "category": item["category"],
                    "answer": item["answer"],
                    "order": item["order"],
                    "is_featured": item["question"] in featured_questions,
                    "is_active": True,
                },
            )

        self.stdout.write(f"- {len(faqs)} FAQs ready")

    def seed_insights(self):
        categories = [
            {
                "name": "Security Guides",
                "slug": "security-guides",
                "description": "Practical guidance for CCTV, alarms and access control.",
                "order": 1,
            },
            {
                "name": "Networking",
                "slug": "networking",
                "description": "Advice about structured networks, Wi-Fi and fibre.",
                "order": 2,
            },
            {
                "name": "Software & Business",
                "slug": "software-business",
                "description": "Business software, automation and digital operations.",
                "order": 3,
            },
            {
                "name": "Project Knowledge",
                "slug": "project-knowledge",
                "description": "Planning, installation, maintenance and project delivery.",
                "order": 4,
            },
            {
                "name": "Company News",
                "slug": "company-news",
                "description": "WorldLink announcements and company updates.",
                "order": 5,
            },
        ]

        category_objects = {}

        for item in categories:
            category, _ = InsightCategory.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "order": item["order"],
                    "is_active": True,
                },
            )
            category_objects[item["slug"]] = category

        now = timezone.now()

        posts = [
            {
                "category": "security-guides",
                "title": "How to choose a CCTV system for business premises",
                "slug": "how-to-choose-cctv-system-for-business-premises",
                "excerpt": (
                    "A practical overview of camera coverage, recording, storage, "
                    "remote viewing, power protection and future expansion."
                ),
                "content": (
                    "A good CCTV system begins with the security requirement, not the camera count. "
                    "Start by identifying entrances, cashier areas, stock rooms, parking spaces and "
                    "other important locations that require clear visibility.\n\n"
                    "Camera type and placement should match the environment. Indoor and outdoor areas "
                    "have different lighting, weather and distance requirements. The recording system "
                    "must also have enough channels and storage for the expected retention period.\n\n"
                    "Internet access is useful for remote viewing, but local recording should continue "
                    "when the internet is unavailable. Power protection and backup power should also be "
                    "considered so that short outages do not interrupt the system.\n\n"
                    "A professional site assessment helps reduce blind spots and ensures the selected "
                    "equipment can support future expansion."
                ),
                "seo_title": "How to Choose CCTV for Business Premises",
                "seo_description": (
                    "Learn what to consider when selecting CCTV cameras, recording, storage, "
                    "remote viewing and backup power for a business."
                ),
                "author_name": "WorldLink Technical Team",
                "is_featured": True,
                "days_ago": 0,
            },
            {
                "category": "networking",
                "title": "Why structured cabling matters in a modern office",
                "slug": "why-structured-cabling-matters-modern-office",
                "excerpt": (
                    "Organized cabling improves reliability, troubleshooting, performance "
                    "and future expansion across office systems."
                ),
                "content": (
                    "Structured cabling creates an organized foundation for computers, printers, "
                    "wireless access points, CCTV cameras, telephones and other connected systems.\n\n"
                    "When cables are properly routed, labelled and terminated, faults are easier to "
                    "identify and maintenance takes less time. A network cabinet, patch panel and cable "
                    "management also protect important connections from accidental damage.\n\n"
                    "A planned installation supports better performance than loose cables and random "
                    "wireless extensions. It also allows the organization to add users, devices and "
                    "departments without rebuilding the entire network.\n\n"
                    "The design should consider current needs, future growth, power, internet service "
                    "and the physical layout of the building."
                ),
                "seo_title": "Why Structured Cabling Matters in Offices",
                "seo_description": (
                    "Understand how structured network cabling improves office reliability, "
                    "maintenance, performance and future expansion."
                ),
                "author_name": "WorldLink Networking Team",
                "is_featured": True,
                "days_ago": 3,
            },
            {
                "category": "project-knowledge",
                "title": "What to prepare before requesting a technology quotation",
                "slug": "what-to-prepare-before-requesting-technology-quotation",
                "excerpt": (
                    "The right project details help a technical team prepare a clearer "
                    "solution, realistic cost and suitable installation plan."
                ),
                "content": (
                    "Before requesting a quotation, prepare a short explanation of the problem you want "
                    "to solve. Include the site location, building type, number of rooms or users and the "
                    "main areas that need coverage or connectivity.\n\n"
                    "For CCTV, mention important monitoring areas and whether remote viewing is required. "
                    "For networking, include the approximate number of users, buildings and internet sources. "
                    "For software, describe the current workflow, records, reports and user roles.\n\n"
                    "Photographs, building drawings or an equipment list can help with early planning, but a "
                    "site assessment may still be necessary for an accurate installation quotation.\n\n"
                    "Clear information reduces changes during installation and helps both the customer and the "
                    "technical team agree on the expected outcome."
                ),
                "seo_title": "Preparing for a Technology Project Quotation",
                "seo_description": (
                    "See which project details to prepare before requesting a CCTV, networking "
                    "or software quotation."
                ),
                "author_name": "WorldLink Projects Team",
                "is_featured": True,
                "days_ago": 6,
            },
            {
                "category": "software-business",
                "title": "Online, offline or hybrid business software: which setup fits?",
                "slug": "online-offline-hybrid-business-software",
                "excerpt": (
                    "Internet reliability, branch structure, devices and reporting needs "
                    "determine the most suitable software deployment."
                ),
                "content": (
                    "Online software allows users to access a central system through the internet and is useful "
                    "for businesses that need shared information across multiple locations.\n\n"
                    "Offline or local-network software can continue operating inside a site even when the internet "
                    "is unavailable. This can be suitable for locations with unreliable connectivity, but backups "
                    "and remote access require careful planning.\n\n"
                    "A hybrid system combines local operation with synchronization to a central server when the "
                    "connection becomes available. It can provide flexibility, but conflict handling, security and "
                    "data synchronization must be designed properly.\n\n"
                    "The correct setup depends on the number of branches, users, devices, internet reliability and "
                    "how quickly management needs consolidated reports."
                ),
                "seo_title": "Online vs Offline vs Hybrid Business Software",
                "seo_description": (
                    "Compare online, offline and hybrid software deployments for shops, branches "
                    "and organisations with different internet conditions."
                ),
                "author_name": "WorldLink Software Team",
                "is_featured": False,
                "days_ago": 10,
            },
            {
                "category": "project-knowledge",
                "title": "Why preventive maintenance protects technology investments",
                "slug": "why-preventive-maintenance-protects-technology-investments",
                "excerpt": (
                    "Regular checks can reveal storage, power, cabling, connectivity and "
                    "software problems before complete system failure."
                ),
                "content": (
                    "Technology systems can continue appearing normal while important components are slowly "
                    "developing faults. A camera may lose night visibility, a storage drive may stop recording or "
                    "a network cable may create intermittent disconnections.\n\n"
                    "Preventive maintenance includes checking device condition, recordings, storage health, power "
                    "supplies, connectors, cable routes, network performance and software updates.\n\n"
                    "Maintenance records also make it easier to identify repeated faults and plan equipment replacement. "
                    "This is especially important for systems responsible for security, access, communication or daily "
                    "business operations.\n\n"
                    "The maintenance frequency should match the environment, equipment type and importance of the system."
                ),
                "seo_title": "Why Preventive Technology Maintenance Matters",
                "seo_description": (
                    "Learn how scheduled maintenance helps prevent CCTV, networking and software "
                    "failures before they disrupt operations."
                ),
                "author_name": "WorldLink Support Team",
                "is_featured": False,
                "days_ago": 14,
            },
            {
                "category": "project-knowledge",
                "title": "Why user training is part of a successful system handover",
                "slug": "why-user-training-matters-system-handover",
                "excerpt": (
                    "A system creates more value when authorized users understand daily operation, "
                    "basic checks, reporting and when to request support."
                ),
                "content": (
                    "Installation is not complete when the equipment is powered on. The people responsible for daily "
                    "operation must understand how to use the system safely and correctly.\n\n"
                    "Training may cover live monitoring, playback, attendance reports, user permissions, sales, stock, "
                    "backups or other functions depending on the project. Administrators should also understand basic "
                    "checks and how to report a fault clearly.\n\n"
                    "Good training reduces accidental changes, incorrect reports and unnecessary downtime. It also helps "
                    "the organization assign responsibility for system operation.\n\n"
                    "Training should be practical, focused on each user's role and supported by clear handover information."
                ),
                "seo_title": "Why User Training Matters After Installation",
                "seo_description": (
                    "Discover why practical user training is essential when handing over CCTV, "
                    "networking, access-control and business software systems."
                ),
                "author_name": "WorldLink Technical Team",
                "is_featured": False,
                "days_ago": 18,
            },
        ]

        for item in posts:
            InsightPost.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "category": category_objects[item["category"]],
                    "title": item["title"],
                    "excerpt": item["excerpt"],
                    "content": item["content"],
                    "author_name": item["author_name"],
                    "published_at": now - timedelta(days=item["days_ago"]),
                    "seo_title": item["seo_title"],
                    "seo_description": item["seo_description"],
                    "is_featured": item["is_featured"],
                    "is_published": True,
                },
            )

        self.stdout.write(
            f"- {len(categories)} insight categories and {len(posts)} posts ready"
        )
