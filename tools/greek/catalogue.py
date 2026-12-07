# -*- coding: utf-8 -*-
"""The 24 core garment models for the Greek division.

MOQ / lead time / price are NOT invented here. They are pulled from what the
live site already publishes, or left null. A number this file makes up becomes
a number a buyer holds us to.
"""
# Verified from the live site (see CLAUDE.md / AUDIT.md): MOQ from 50,
# samples from 20, quote in 24h. Anything else stays null = "ask".
SITE_MOQ = 50
SITE_SAMPLE_MOQ = 20

P = lambda sku,name,slug,cat,fabric,gsm,deco,moq=None,**kw: dict(
    sku=sku, name=name, slug=slug, category=cat, base_fabric=fabric,
    gsm_options=gsm, decoration=deco, moq=moq or SITE_MOQ,
    sample_moq=SITE_SAMPLE_MOQ, lead_time=None, price_status="quote_on_request",
    size_chart="standard_us_adult", customization_zones=kw.get("zones",
        ["front_chest","back","left_sleeve","right_sleeve"]),
    spec_status=kw.get("spec","proposed"), **{k:v for k,v in kw.items() if k not in ("zones","spec")})

EMB  = ["embroidery","chenille_patch","tackle_twill","screen_print","heat_transfer"]
KNIT = ["embroidery","chenille_patch","tackle_twill","screen_print","dtg","heat_transfer"]
LGHT = ["embroidery","screen_print","dtg","heat_transfer","sublimation"]
HEAD = ["embroidery","3d_puff_embroidery","woven_patch"]
BAG  = ["embroidery","screen_print","woven_patch"]

CATALOGUE = [
 P("FGA-JKT-001","Satin Line Jacket","satin-line-jacket","outerwear","Polyester satin twill",[180,210],EMB,
   zones=["front_chest","back","left_sleeve","right_sleeve","collar"]),
 P("FGA-JKT-002","Coach Jacket","coach-jacket","outerwear","Poly taslan shell",[200,240],EMB),
 P("FGA-JKT-003","Quilted Bomber Jacket","quilted-bomber-jacket","outerwear","Poly shell / quilted lining",[220,260],EMB),
 P("FGA-JKT-004","Wool Varsity Jacket","wool-varsity-jacket","outerwear","Melton wool / leather sleeve",[600,750],EMB,
   zones=["front_chest","back","left_sleeve","right_sleeve","collar","pocket"]),
 P("FGA-JKT-005","Twill Varsity Jacket","twill-varsity-jacket","outerwear","Cotton twill / PU sleeve",[320,380],EMB),
 P("FGA-JKT-006","Anorak","anorak","outerwear","Poly ripstop",[160,200],EMB),
 P("FGA-FLC-007","Heavyweight Hoodie","heavyweight-hoodie","fleece","Heavyweight cotton fleece",[280,320,380,450],KNIT),
 P("FGA-FLC-008","Zip Hoodie","zip-hoodie","fleece","Heavyweight cotton fleece",[280,320,380,450],KNIT),
 P("FGA-FLC-009","Crewneck Sweatshirt","crewneck-sweatshirt","fleece","Brushed-back fleece",[280,320,380],KNIT),
 P("FGA-FLC-010","Cropped Sweatshirt","cropped-sweatshirt","fleece","French terry",[280,320],KNIT),
 P("FGA-TEE-011","Premium T-Shirt","premium-t-shirt","tops","Combed ring-spun cotton",[180,210,240,280],LGHT),
 P("FGA-TEE-012","Polo Shirt","polo-shirt","tops","Cotton pique",[200,220,240],LGHT),
 P("FGA-JSY-013","Baseball Jersey","baseball-jersey","jerseys","Poly mesh / cotton blend",[180,210],EMB),
 P("FGA-JSY-014","Basketball Jersey","basketball-jersey","jerseys","Performance poly mesh",[150,180],["sublimation","tackle_twill","embroidery","screen_print"]),
 P("FGA-JSY-015","Football Jersey","football-jersey","jerseys","Performance poly mesh",[180,210],["sublimation","tackle_twill","screen_print"]),
 P("FGA-JSY-016","Hockey Jersey","hockey-jersey","jerseys","Poly air-knit",[220,260],["sublimation","tackle_twill","embroidery"]),
 P("FGA-SET-017","Tracksuit","tracksuit","sets","Poly tricot / French terry",[260,300,340],EMB),
 P("FGA-SET-018","Fleece Matching Set","fleece-matching-set","sets","Heavyweight cotton fleece",[280,320,380],KNIT),
 P("FGA-ACC-019","Graduation Stole","graduation-stole","accessories","Polyester satin",[150,180],["embroidery","screen_print"],
   zones=["left_panel","right_panel","back_yoke"]),
 P("FGA-ACC-020","Snapback Cap","snapback-cap","headwear","Cotton twill / poly mesh",None,HEAD,
   zones=["front_panel","side_panel","back","underbrim"]),
 P("FGA-ACC-021","Bucket Hat","bucket-hat","headwear","Cotton twill",None,HEAD,
   zones=["front_panel","side_panel","underbrim"]),
 P("FGA-BAG-022","Tote Bag","tote-bag","bags","Cotton canvas",[280,340],BAG,zones=["front","back"]),
 P("FGA-BAG-023","Duffel Bag","duffel-bag","bags","600D poly / canvas",None,BAG,zones=["side_panel","end_panel"]),
 P("FGA-ACC-024","Custom Patches","custom-patches","accessories","Chenille / embroidered twill",None,
   ["chenille","embroidery","woven","leather_debossed"],zones=["patch_face"]),
]

if __name__ == "__main__":
    import json, io, pathlib
    d = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3/docs/greek-apparel")
    d.mkdir(parents=True, exist_ok=True)
    data = {"schema_version":1,"generated":"2026-12-08",
            "moq_source":"live site: MOQ from 50, samples from 20",
            "price_note":"No prices in this file. Every product is quote_on_request.",
            "lead_time_note":"null on purpose - not yet confirmed by the owner for these models.",
            "products":CATALOGUE}
    io.open(d/"PRODUCT_CATALOGUE.json","w",encoding="utf-8",newline="\n").write(
        json.dumps(data,indent=2,ensure_ascii=False))
    print("products:",len(CATALOGUE))
    print("categories:",sorted(set(p['category'] for p in CATALOGUE)))
    print("skus unique:",len(set(p['sku'] for p in CATALOGUE))==len(CATALOGUE))
    print("any invented price:",any(p['price_status']!='quote_on_request' for p in CATALOGUE))
    print("any invented lead time:",any(p['lead_time'] for p in CATALOGUE))
