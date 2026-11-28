# WorldLink Shop roadmap

**Non-negotiable:** preserve the approved Option E storefront, catalogue, uploaded media, customer data and existing notification integrations. No online payments, EvPay checkout, automatic charging or stock deduction without a separately approved project. Customers request an order; staff verify final cost, stock, compatibility, delivery and payment arrangements. SMS and email depend on the providers; WhatsApp is a customer-controlled direct link.

## Phase 1 — storefront (approved locally)
Category navigation, search, filters, genuine discounts, pricing, responsive cards, pagination, wishlist, comparison, quick view, recently viewed products and product photo enlargement.

## Phase 2 — advanced experience (11 local tests passed, per user log)
Live photo autocomplete, basket drawer, mobile shopping dock, product details, delivery/collection, reference receipt, SMS/email acknowledgement and WhatsApp follow-up. Still to add: approved manufacturer datasheets and verified compatibility/accessory relationships. No invented documents or reviews.

## Phase 3 — guided equipment selections (this patch)
CCTV (4/8/16-camera presets), Wi-Fi business, access control and electric fence selection builders. Uses real current product data and existing basket. Match by product-name/model keywords; results are suggestions, not certified compatibility. No automatic selection or fixed kit price; missing products can be requested separately. Package templates use existing images or line icons. Product JSON-LD and specification/feature search. No database migrations. Existing Phase 2 notification/request flow unchanged.

## Phase 4 — order management, no payment gateway (planned)
Structured order records and item snapshots; customer contact and delivery/collection; staff quotation and confirmation; secure reference-based tracking; status changes; SMS/email updates; WhatsApp direct follow-up; delivery charges; quantity-based stock tracking, reservation and adjustment with transactional safeguards. Additive migrations after tested database backup. No payment processing in shop.

## Phase 5 — commercial management (planned)
Dashboard for confirmed orders and manually recorded sales; product views and searches with privacy safeguards; stock alerts; bulk price editing; coupon rules and timed promotions; moderated/verified reviews; PDF quotations; Excel exports; order management and optional customer accounts. Actual sales metrics must not count unconfirmed requests as revenue.

## Phase 6 — search and discovery (partly begun in Phase 3)
Product schema, accurate individual SEO, downloadable manufacturer datasheets, verified accessory/compatibility mappings, optimized WebP derivatives (never replace original uploads), performance tests, delivery/returns/warranty policy pages approved by the owner, a product feed and Merchant Center eligibility review. Do not promise Google Merchant acceptance: a quotation-only shop may not meet checkout requirements. Public AI-friendly descriptions are not a guarantee of AI indexing.

## Install Phase 3
Use the existing Phase 2 project root (the user's folder: worldlink_security_starter). Review or commit local changes before extracting. This archive replaces only the Phase 2 catalogue views/routes, shop/detail templates and catalogue CSS, and adds the package builder, package templates, tests and this roadmap. Do not re-extract Phase 2 over Phase 3.

    Expand-Archive -Path "$HOME\Downloads\WorldLink_Shop_Phase3.zip" -DestinationPath "." -Force
    python manage.py check
    python manage.py makemigrations --check --dry-run
    python manage.py test catalog.test_shop_upgrade catalog.test_shop_packages --verbosity 2
    python manage.py runserver

Check /shop/, /shop/packages/, /shop/packages/cctv/ and one actual product detail. Confirm prices/photos and existing basket/receipt flow. The existing 11 tests and new regression tests need to run against local Django; no live external messages are sent by the new package tests. Full Django execution was unavailable in the build container. No database, media, environment, global menu or payment files in this archive.
