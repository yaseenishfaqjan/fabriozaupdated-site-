# -*- coding: utf-8 -*-
"""Per-organization editorial for the nine public collection pages.

Nine near-identical pages are a doorway-page pattern: Google either ignores
them or treats the set as thin. Each page therefore carries its own lede,
its own garment selection and its own FAQ. Facts come from registry.py and
are published ONLY where fact_verification says the organization's own site
confirmed them.

NOTHING HERE MAY CLAIM A LICENCE. FABRIOZA holds none. Every page uses the
organization's NAME descriptively, carries a non-affiliation notice, and
points the reader at that organization's OWN vendor programme.
"""

ORG_EDIT = {
 "apa": dict(
   focus="line jackets and graduation regalia",
   skus=("FGA-JKT-001","FGA-JKT-004","FGA-ACC-019","FGA-TEE-011","FGA-FLC-007","FGA-TEE-012"),
   lede="Chapters of Alpha Phi Alpha Fraternity, Inc. come to us for two things above all: "
        "line jackets that survive a decade of wear, and graduation regalia that photographs "
        "cleanly. We cut both from scratch &mdash; satin twill shells with quilted lining, and "
        "polyester satin stoles finished to a clean edge.",
   faq=[("Can you match our chapter's jacket to one from years ago?",
         "Usually. Send photographs and, if you still have it, the garment itself. We pattern "
         "from a physical sample more accurately than from a picture."),
        ("Do you handle alumni chapter orders separately from undergraduate?",
         "Yes. Alumni chapters typically order polos, quarter-zips and outerwear in a wider "
         "size range; the minimum is the same 50 pieces per style.")]),
 "aka": dict(
   focus="satin line jackets, knitwear and event polos",
   skus=("FGA-JKT-001","FGA-TEE-012","FGA-ACC-019","FGA-FLC-007","FGA-TEE-011","FGA-SET-017"),
   lede="Alpha Kappa Alpha Sorority, Inc. chapters order across a wider colour range than most, "
        "and the two published colours are both difficult: a soft pink that goes chalky in cheap "
        "polyester and a green that shifts under warehouse light. We dye to a signed lab dip "
        "rather than to a screen, which is the only way either colour arrives as intended.",
   faq=[("Can you hit our exact pink and green?",
         "We can match to a physical swatch or a Pantone reference that you supply or that your "
         "licensor supplies. We do not quote a colour from a hex value read off a website &mdash; "
         "including our own."),
        ("Do you make luncheon and conference wear, not just jackets?",
         "Yes. Polos, shells, knit twinsets and tailored lightweight pieces all run on the same "
         "50-piece minimum.")]),
 "kap": dict(
   focus="wool varsity jackets and heavyweight crewnecks",
   skus=("FGA-JKT-004","FGA-JKT-001","FGA-FLC-007","FGA-FLC-009","FGA-TEE-011","FGA-ACC-019"),
   lede="Kappa Alpha Psi Fraternity, Inc. chapters buy outerwear that has to hold a shape. "
        "Our wool varsity runs 600&ndash;750 GSM melton with a genuine leather sleeve, a knit "
        "collar and cuff dyed to match, and a quilted body lining &mdash; the construction that "
        "survives being worn, not stored.",
   faq=[("Leather sleeves or synthetic?",
         "Both. Genuine cowhide is the default on the varsity; PU is available and lands roughly "
         "a third cheaper, which matters on a large line order."),
        ("Can you do chenille work?",
         "Yes &mdash; chenille patches, bullion and applique are all in-house, as is the felt "
         "backing and merrow edge.")]),
 "opp": dict(
   focus="heavyweight fleece and durable outerwear",
   skus=("FGA-FLC-007","FGA-JKT-004","FGA-JKT-001","FGA-SET-017","FGA-TEE-011","FGA-ACC-020"),
   lede="Omega Psi Phi Fraternity, Inc. chapters put apparel through more physical wear than "
        "almost any customer we have. We build for it: 400&ndash;450 GSM loopback fleece, "
        "double-needle shoulder and armhole seams, bartacked pocket corners, and ribbing with "
        "enough elastane to come back to shape.",
   faq=[("Will the fleece survive step practice and then a season of wear?",
         "That is what the heavier weight and the reinforced seams are for. We will send a "
         "pre-production sample so you can test it before committing to bulk."),
        ("Can you do puff print and 3D embroidery on the same garment?",
         "Yes. Mixed decoration is normal on these orders; it affects the unit price, not the "
         "minimum.")]),
 "dst": dict(
   focus="satin line jackets, stoles and conference wear",
   skus=("FGA-JKT-001","FGA-ACC-019","FGA-TEE-012","FGA-FLC-007","FGA-TEE-011","FGA-SET-017"),
   lede="Delta Sigma Theta Sorority, Inc. chapters order heavily around dated events &mdash; "
        "founders' day, regional conferences, graduation. That makes the calendar the hard part, "
        "not the garment. Tell us the date you need them in hand and we will work the schedule "
        "backwards from it before quoting.",
   faq=[("How far ahead should a chapter order for a conference?",
         "Send the brief as early as you can and we will give you a real date rather than an "
         "optimistic one. Sampling and approval, not production, is usually what eats the time."),
        ("Can you ship to multiple chapter addresses from one order?",
         "Yes, split shipping is available on a single production run.")]),
 "pbs": dict(
   focus="tracksuits, crewnecks and conclave apparel",
   skus=("FGA-SET-017","FGA-FLC-009","FGA-FLC-007","FGA-JKT-001","FGA-TEE-011","FGA-TEE-012"),
   lede="Phi Beta Sigma Fraternity, Inc. chapters order a lot of matched sets, and a set is "
        "harder than it looks: the jacket and the trouser have to come out of the same dye lot "
        "or they will not read as a pair in daylight. We cut and dye them together for that "
        "reason, and we will say so on the quote.",
   faq=[("Can the jacket and joggers be guaranteed to match?",
         "Only if they are run together, which is how we schedule them. Ordering the two halves "
         "months apart is the one case where we cannot promise a match."),
        ("Do you make a lighter-weight set for warm-weather chapters?",
         "Yes &mdash; the same patterns run in a 240 GSM French terry and in woven polyester.")]),
 "zpb": dict(
   focus="satin jackets, event polos and stoles",
   skus=("FGA-JKT-001","FGA-TEE-012","FGA-ACC-019","FGA-FLC-007","FGA-TEE-011","FGA-ACC-020"),
   lede="Zeta Phi Beta Sorority, Inc. operates a published licensed-vendor programme and a "
        "verified vendor list, which makes the route here unusually clear: a chapter can bring "
        "us the production and keep the branding with a licensed partner. We are happy to work "
        "either way, and we will tell you which pieces of an order we can and cannot decorate.",
   faq=[("We work with a licensed vendor already &mdash; can you still help?",
         "Yes, and that is the cleanest arrangement. We manufacture; your licensed partner "
         "handles the artwork and the licence. Many of our orders run exactly this way."),
        ("What is your minimum for an event order?",
         "50 pieces per style, or 20 for a sample run.")]),
 "sgr": dict(
   focus="hoodies, Boul&eacute; polos and outerwear",
   skus=("FGA-FLC-007","FGA-TEE-012","FGA-JKT-001","FGA-SET-017","FGA-TEE-011","FGA-ACC-019"),
   lede="Sigma Gamma Rho Sorority, Inc. chapters order a lot of soft goods and relatively little "
        "hard outerwear, so the thing that decides the order is handfeel. We run combed "
        "ring-spun cotton rather than carded, and brushed-back fleece rather than open-end, "
        "which is a cost difference you can feel in the first wash.",
   faq=[("Why does your t-shirt cost more than a blank wholesaler's?",
         "Because it is not a blank &mdash; it is cut to your pattern in your fabric. For small "
         "quantities a printed blank is genuinely cheaper, and we will tell you so."),
        ("Can you do tone-on-tone embroidery?",
         "Yes, and it is the most common request we get on hoodies.")]),
 "ipt": dict(
   focus="varsity jackets and heavyweight fleece",
   skus=("FGA-JKT-004","FGA-FLC-007","FGA-JKT-001","FGA-TEE-011","FGA-FLC-009","FGA-ACC-019"),
   lede="Iota Phi Theta Fraternity, Inc. is the youngest of the nine and its chapters tend to "
        "order smaller runs more often. Our 50-piece minimum and 20-piece sample run exist for "
        "exactly that pattern &mdash; you do not need a 300-unit order to get factory-direct "
        "construction.",
   faq=[("Is 50 pieces really the minimum, per style?",
         "Yes, per style and per colourway. A 50-piece hoodie order and a 50-piece tee order are "
         "two separate minimums, not 100 of one thing."),
        ("Can we reorder later at the same spec?",
         "Yes. We keep the pattern and the approved sample on file, so a reorder skips sampling.")]),
}
