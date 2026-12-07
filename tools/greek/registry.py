# -*- coding: utf-8 -*-
"""Divine Nine organization registry.

TWO KINDS OF COLOUR LIVE HERE AND THEY MUST NOT BE CONFUSED.

  preview_hex      - provisional, for WEBSITE PREVIEW ONLY. Chosen by us to sit
                     close to the published colour NAME. Not supplied by the
                     organization, not approved by anyone, and NEVER to be quoted
                     to a customer or sent to a dyehouse.
  approved_textile - the real thing: Pantone/thread references signed off by the
                     licensor. null until evidence exists. A garment is never
                     quoted from preview_hex.

licensing_status is 'research_only' for all nine. That is still the truth:
FABRIOZA holds no Greek licence, and this registry must never be edited to say
otherwise without a licence document to point at.

publication_status became 'published_unbranded' on 8 Dec 2026 (owner's decision).
That is NOT a licence. It means the nine pages are public and describe the
manufacturing FABRIOZA sells to chapters, using each organization's NAME only.
may_publish_branded stays False: no letters, crest, shield, seal or founders'
imagery goes on a page or a garment image, and no page claims FABRIOZA is a
licensed, official or approved vendor of anyone.

Founding facts were checked against each organization's OWN site on 8 Dec 2026.
Eight confirmed; Delta Sigma Theta's site refused the request, so its founding
facts are NOT published. fact_verification records which is which.
"""

ORGS = [
 dict(id="apa", slug="alpha-phi-alpha", name="Alpha Phi Alpha Fraternity, Inc.",
      letters="\u0391\u03a6\u0391", nickname="Alphas", type="fraternity",
      founded="1906-12-04", founded_year=1906, institution="Cornell University",
      council="National Pan-Hellenic Council",
      colors=[("Black","#0B0B0B"),("Old Gold","#C9A227")],
      website="https://apa1906.net", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="aka", slug="alpha-kappa-alpha", name="Alpha Kappa Alpha Sorority, Inc.",
      letters="\u0391\u039a\u0391", nickname="AKAs", type="sorority",
      founded="1908-01-15", founded_year=1908, institution="Howard University",
      council="National Pan-Hellenic Council",
      colors=[("Salmon Pink","#F2A7A0"),("Apple Green","#8DB600")],
      website="https://aka1908.com", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="kap", slug="kappa-alpha-psi", name="Kappa Alpha Psi Fraternity, Inc.",
      letters="\u039a\u0391\u03a8", nickname="Kappas", type="fraternity",
      founded="1911-01-05", founded_year=1911, institution="Indiana University Bloomington",
      council="National Pan-Hellenic Council",
      colors=[("Crimson","#9E1B32"),("Cream","#F1E8D6")],
      website="https://kappaalphapsi1911.com", licensing_ref="https://mediakit.kappaalphapsi1911.com/"),
 dict(id="opp", slug="omega-psi-phi", name="Omega Psi Phi Fraternity, Inc.",
      letters="\u03a9\u03a8\u03a6", nickname="Ques", type="fraternity",
      founded="1911-11-17", founded_year=1911, institution="Howard University",
      council="National Pan-Hellenic Council",
      colors=[("Royal Purple","#4B2E83"),("Old Gold","#C9A227")],
      website="https://oppf.org", licensing_ref="https://oppf.org/vendors/"),
 dict(id="dst", slug="delta-sigma-theta", name="Delta Sigma Theta Sorority, Inc.",
      letters="\u0394\u03a3\u0398", nickname="Deltas", type="sorority",
      founded="1913-01-13", founded_year=1913, institution="Howard University",
      council="National Pan-Hellenic Council",
      colors=[("Crimson","#9E1B32"),("Cream","#F1E8D6")],
      website="https://deltasigmatheta.org", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="pbs", slug="phi-beta-sigma", name="Phi Beta Sigma Fraternity, Inc.",
      letters="\u03a6\u0392\u03a3", nickname="Sigmas", type="fraternity",
      founded="1914-01-09", founded_year=1914, institution="Howard University",
      council="National Pan-Hellenic Council",
      colors=[("Royal Blue","#1B41A8"),("Pure White","#FFFFFF")],
      website="https://phibetasigma1914.org", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="zpb", slug="zeta-phi-beta", name="Zeta Phi Beta Sorority, Inc.",
      letters="\u0396\u03a6\u0392", nickname="Zetas", type="sorority",
      founded="1920-01-16", founded_year=1920, institution="Howard University",
      council="National Pan-Hellenic Council",
      colors=[("Royal Blue","#1B41A8"),("White","#FFFFFF")],
      website="https://zphib1920.org", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="sgr", slug="sigma-gamma-rho", name="Sigma Gamma Rho Sorority, Inc.",
      letters="\u03a3\u0393\u03a1", nickname="SGRhos", type="sorority",
      founded="1922-11-12", founded_year=1922, institution="Butler University",
      council="National Pan-Hellenic Council",
      colors=[("Royal Blue","#1B41A8"),("Gold","#C9A227")],
      website="https://sgrho1922.org", licensing_ref="https://greeklicensing.com/licensing/info"),
 dict(id="ipt", slug="iota-phi-theta", name="Iota Phi Theta Fraternity, Inc.",
      letters="\u0399\u03a6\u0398", nickname="Iotas", type="fraternity",
      founded="1963-09-19", founded_year=1963, institution="Morgan State University",
      council="National Pan-Hellenic Council",
      colors=[("Charcoal Brown","#4A3728"),("Gilded Gold","#C9A227")],
      website="https://iotaphitheta.org", licensing_ref="https://iotaphitheta.org/become-a-vendor/"),
]

VERIFICATION = {
  "apa":  ('confirmed_official_site', 'https://apa1906.net/',
           'colour_names_unconfirmed', 'https://apa1906.net/licensing-application/'),
  "aka":  ('confirmed_official_site', 'https://aka1908.com/about/our-history/',
           'colour_names_confirmed', 'https://aka1908.com'),
  "kap":  ('confirmed_official_site', 'https://www.kappaalphapsi1911.com/',
           'colour_names_unconfirmed', 'https://www.kappaalphapsi1911.com/vendor-program'),
  "opp":  ('confirmed_official_site', 'https://oppf.org/',
           'colour_names_unconfirmed', 'https://oppf.org/omega-vendors/'),
  "dst":  ('unconfirmed_site_blocked', 'https://deltasigmatheta.org',
           'colour_names_unconfirmed', 'https://deltasigmatheta.org'),
  "pbs":  ('confirmed_official_site', 'https://phibetasigma1914.org/about-history/',
           'colour_names_unconfirmed', 'https://phibetasigma1914.org'),
  "zpb":  ('confirmed_official_site', 'https://zphib1920.org/about/our-history/',
           'colour_names_unconfirmed', 'https://zphib1920.org/how-to-become-a-licensed-vendor/'),
  "sgr":  ('confirmed_official_site', 'https://sgrho1922.org/her-story/',
           'colour_names_confirmed', 'https://sgrho1922.org/vendors/'),
  "ipt":  ('confirmed_official_site', 'https://iotaphitheta.org/',
           'colour_names_unconfirmed', 'https://iotaphitheta.org/become-a-vendor/'),
}

def build():
    out = []
    for o in ORGS:
        out.append({
          "id": o["id"], "slug": o["slug"], "name": o["name"],
          "greek_letters": o["letters"], "common_name": o["nickname"],
          "organization_type": o["type"], "council": o["council"],
          "founded_date": o["founded"], "founded_year": o["founded_year"],
          "founding_institution": o["institution"],
          "official_color_names": [c[0] for c in o["colors"]],
          "preview_colors": [{"name": c[0], "preview_hex": c[1],
                              "status": "PROVISIONAL - website preview only",
                              "approved_for_manufacturing": False} for c in o["colors"]],
          "approved_textile_colors": None,
          "approved_thread_colors": None,
          "official_website": o["website"],
          "licensing_reference_url": o["licensing_ref"],
          "licensing_status": "research_only",
          "licence_evidence": None, "licence_expiry": None,
          "authorized_territories": [], "authorized_sales_channels": [],
          "approved_product_categories": [],
          "approved_asset_references": [],
          "asset_usage_restrictions":
            "Name, Greek letters, crest, shield, seal and founders' imagery are "
            "protected marks. No commercial use without a written licence. "
            "Unbranded garment concepts only until licensing_status is 'authorized'.",
          "publication_status": "published_unbranded",
          "may_publish_branded": False,
          "source_urls": [o["website"], o["licensing_ref"], VERIFICATION[o["id"]][1]],
          "fact_verification": VERIFICATION[o["id"]][0],
          "fact_source_url": VERIFICATION[o["id"]][1],
          "colour_name_verification": VERIFICATION[o["id"]][2],
          "vendor_programme_url": VERIFICATION[o["id"]][3],
          "research_date": "2026-12-08",
          "verification_date": "2026-12-08",
        })
    return out

if __name__ == "__main__":
    import json, io, pathlib
    d = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3/docs/greek-apparel")
    d.mkdir(parents=True, exist_ok=True)
    data = {"schema_version": 1, "generated": "2026-12-08",
            "licence_note": "FABRIOZA holds NO Greek licence. All nine are research_only.",
            "organizations": build()}
    io.open(d/"ORGANIZATION_SOURCE_REGISTRY.json","w",encoding="utf-8",newline="\n").write(
        json.dumps(data, indent=2, ensure_ascii=False))
    print("orgs:", len(data["organizations"]))
    print("branded publishable:", sum(1 for o in data["organizations"] if o["may_publish_branded"]))
