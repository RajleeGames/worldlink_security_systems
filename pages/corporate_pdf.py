"""One-page public capability statement built from actual SiteSettings."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable


def build_profile_pdf(site):
    def get(key, default=""):
        value = site.get(key, default) if isinstance(site, dict) else getattr(site, key, default)
        return str(value or default).strip()

    company = get("company_name", "WorldLink Security Systems")
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                            topMargin=17*mm, bottomMargin=19*mm,
                            title=company + " - Company profile", author=company)
    ink = colors.HexColor("#172033")
    blue = colors.HexColor("#116fa6")
    muted = colors.HexColor("#526171")
    styles = {
        "title": ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=ink, spaceAfter=5),
        "sub": ParagraphStyle("Sub", fontName="Helvetica", fontSize=10, leading=14, textColor=blue, spaceAfter=9),
        "h": ParagraphStyle("Heading", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=ink, spaceBefore=11, spaceAfter=4, keepWithNext=True),
        "p": ParagraphStyle("Body", fontName="Helvetica", fontSize=9.4, leading=13.5, textColor=muted, spaceAfter=4),
    }
    story = []
    def add(text, style="p"):
        story.append(Paragraph(escape(str(text)).replace("\n", "<br/>"), styles[style]))
    logo = None if isinstance(site, dict) else getattr(site, "logo", None)
    if logo:
        try:
            with logo.open("rb") as f:
                raw = f.read(5*1024*1024+1)
            if len(raw) <= 5*1024*1024:
                image = Image(BytesIO(raw))
                image._restrictSize(40*mm, 19*mm)
                image.hAlign = "LEFT"
                story.extend([image, Spacer(1, 4*mm)])
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    add(company, "title")
    add(get("tagline", "Linking Security to Every Corner!"), "sub")
    story.append(HRFlowable(width="100%", thickness=0.7, color=blue, spaceAfter=10))
    add("COMPANY PROFILE / CAPABILITY STATEMENT", "sub")
    add("Based in Moshi, Kilimanjaro, Tanzania. Integrated security, network infrastructure, GPS tracking and business software for homes, businesses and institutions.")
    add("Technical capabilities", "h")
    for text in ["Security: CCTV, access control, alarms, electric fencing and gate automation.", "Networking: structured cabling, fibre, Wi-Fi, routing and switching.", "Tracking: GPS vehicle monitoring and fleet system integration.", "Software: POS/ERP, school administration, hotspot management and custom systems."]:
        add(text)
    add("Corporate services", "h")
    add("Equipment procurement, site assessments, installation, commissioning, user handover, technical assistance and maintenance agreements subject to an agreed scope.")
    add("Industries served", "h")
    add("Retail, education, hospitality, transport, industrial sites and commercial properties. Contact our team to confirm project coverage and technical requirements.")
    add("Credentials & project references", "h")
    add("Current published credentials: worldlinksecurity.co.tz/certifications/\nProject portfolio: worldlinksecurity.co.tz/projects/\nManufacturer status, documentation and warranty terms should be confirmed for each procurement.")
    add("Contact", "h")
    street, address = get("street_address"), get("address", "Moshi, Kilimanjaro, Tanzania")
    add(" | ".join(dict.fromkeys(x for x in [street,address] if x)))
    add(" | ".join(x for x in [get("primary_phone"), get("secondary_phone"), get("email")] if x))
    add("worldlinksecurity.co.tz | " + get("working_hours", "Contact our team for opening hours"))
    def footer(canvas, doc):
        canvas.saveState(); canvas.setFillColor(muted); canvas.setFont("Helvetica", 8)
        canvas.drawString(20*mm, 11*mm, "WorldLink Security Systems | Public capability statement")
        canvas.drawRightString(190*mm, 11*mm, str(doc.page)); canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()
