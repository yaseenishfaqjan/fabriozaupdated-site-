# -*- coding: utf-8 -*-
"""Greek division image generation.

Design notes that cost money to learn, so they are written down:
  * 2K, not 1K. 928x1152 is too small for a product page with zoom; 1856x2304
    is. Costs $0.101 vs $0.067 - worth it on a hero, not on a thumbnail.
  * NEVER ask the model for text. It garbles lettering. Wordmarks get
    composited later with PIL.
  * Colours drift, badly, on contrast TRIM. First test put brown cuffs on a
    hoodie that asked for apple green. Prompts name the colour three ways and
    say what it must NOT be.
  * Resume is skip-if-exists. A rerun after a rate-limit must not re-bill
    images already on disk.
"""
import io, json, os, pathlib, sys, time
from google import genai
from google.genai import types

ROOT = pathlib.Path(r"C:/Users/PCL/Downloads/fabrioza-deployment-v3")
OUT  = ROOT/"assets-master"/"greek"   # masters, NOT dist - see optimize.py
MAN  = ROOT/"docs"/"greek-apparel"/"PRODUCT_IMAGE_MANIFEST.json"
OUT.mkdir(parents=True, exist_ok=True); MAN.parent.mkdir(parents=True, exist_ok=True)

PRICE = {"1K":0.067,"2K":0.101}
BUDGET = float(os.environ.get("GREEK_BUDGET","10.00"))
PACE = 8

STYLE = ("Premium e-commerce catalogue product photograph. Seamless light grey (#EEEEEE) "
         "studio background, soft even three-point lighting, subtle contact shadow beneath. "
         "Garment on an invisible mannequin, centred, entire garment inside the frame with "
         "clear margin. Razor-sharp fabric texture, visible stitching and trim detail. "
         "Photorealistic, 85mm lens, shallow falloff. STRICTLY NO text, NO letters, NO "
         "numbers, NO words, NO logos, NO emblems, NO crests, NO monograms, NO brand marks, "
         "NO labels, NO watermarks anywhere in the image. The garment is completely blank.")

# Brand-neutral colourway on purpose: these publish NOW with no licence exposure.
NEUTRAL = ("deep charcoal black body with tonal black trim")

JOBS = [
 ("FGA-JKT-001","satin-line-jacket","A satin line jacket, three-quarter front view, lustrous "
  "polyester satin body and set-in sleeves, ribbed knit collar cuffs and waistband with twin "
  "stripe tipping, metal snap-button placket, two welt side pockets, quilted lining visible at "
  "the open front. Colour: deep charcoal black satin with tonal black and silver-grey rib."),
 ("FGA-JKT-002","coach-jacket","A coach jacket, three-quarter front view, matte poly taslan "
  "shell, snap-button front placket, flat ribbed collar, elasticated cuffs and hem, two slash "
  "side pockets, soft jersey lining. Colour: deep charcoal black with tonal black trim."),
 ("FGA-JKT-003","quilted-bomber-jacket","A quilted bomber jacket, three-quarter front view, "
  "diamond-quilted poly shell, full-length metal zip, ribbed collar cuffs and hem, two zip "
  "side pockets. Colour: deep charcoal black with tonal black rib and gunmetal zip."),
 ("FGA-JKT-004","wool-varsity-jacket","A heavyweight wool-body varsity jacket, three-quarter "
  "front view, melton wool body with visible nap, full-grain leather raglan sleeves, striped "
  "ribbed collar cuffs and hem, leather-covered snap buttons, leather-welt slash pockets, "
  "chainstitch topstitching. Colour: deep charcoal black melton with black leather sleeves "
  "and black-and-cream striped rib."),
 ("FGA-JKT-005","twill-varsity-jacket","A twill varsity jacket, three-quarter front view, "
  "cotton twill body, contrast PU leather-look raglan sleeves, striped ribbed collar cuffs and "
  "hem, snap placket, welt pockets. Colour: deep charcoal black twill with black sleeves."),
 ("FGA-JKT-006","anorak","A half-zip pullover anorak, three-quarter front view, matte poly "
  "ripstop shell, large kangaroo front pocket with zip, adjustable hood with drawcords, "
  "elasticated cuffs. Colour: deep charcoal black with tonal black hardware."),
 ("FGA-FLC-007","heavyweight-hoodie","A heavyweight 450gsm brushed-fleece pullover hoodie, "
  "three-quarter front view, double-layer lined hood, flat drawcords with metal tips, kangaroo "
  "pocket with bar-tack reinforcement, heavy loopback fleece texture, ribbed cuffs and hem. "
  "Colour: deep charcoal black throughout, tonal black cords."),
 ("FGA-FLC-008","zip-hoodie","A heavyweight full-zip fleece hoodie, three-quarter front view, "
  "YKK-style metal zip, lined hood with flat drawcords, two zip side pockets, ribbed cuffs and "
  "hem, heavy loopback fleece. Colour: deep charcoal black with gunmetal zip."),
 ("FGA-FLC-009","crewneck-sweatshirt","A heavyweight brushed-back fleece crewneck sweatshirt, "
  "three-quarter front view, ribbed crew collar with V-insert stitch detail, set-in sleeves, "
  "ribbed cuffs and hem, dense fleece texture. Colour: deep charcoal black."),
 ("FGA-FLC-010","cropped-sweatshirt","A cropped French terry sweatshirt, three-quarter front "
  "view, raw-edge cropped hem sitting at the waist, dropped shoulder, ribbed crew collar, wide "
  "ribbed cuffs, loopback terry texture. Colour: deep charcoal black."),
 ("FGA-TEE-011","premium-t-shirt","A premium heavyweight combed ring-spun cotton t-shirt, "
  "three-quarter front view, structured ribbed crew collar, set-in sleeves with double-needle "
  "hem, straight body, dense opaque jersey. Colour: deep charcoal black."),
 ("FGA-TEE-012","polo-shirt","A cotton pique polo shirt, three-quarter front view, flat ribbed "
  "knit collar, three-button placket with tonal buttons, ribbed sleeve cuffs, side vents, "
  "visible pique waffle texture. Colour: deep charcoal black."),
 ("FGA-JSY-013","baseball-jersey","A button-front baseball jersey, three-quarter front view, "
  "full-button placket with tonal buttons, contrast raglan three-quarter sleeves, ribbed collar "
  "and cuffs with twin stripe tipping. Colour: cream body with deep charcoal black raglan "
  "sleeves and black-and-cream striped rib."),
 ("FGA-JSY-014","basketball-jersey","A sleeveless basketball jersey, front view, lightweight "
  "performance poly mesh with visible perforation, deep V-neck ribbed collar, wide armholes "
  "with contrast binding, drop-tail hem. Colour: deep charcoal black with cream binding."),
 ("FGA-JSY-015","football-jersey","An American football jersey, three-quarter front view, "
  "performance poly mesh body, reinforced shoulder panels, contrast sleeve inserts, elasticated "
  "sleeve openings, drop-tail hem. Colour: deep charcoal black with cream shoulder inserts."),
 ("FGA-JSY-016","hockey-jersey","An ice hockey jersey, three-quarter front view, heavy poly "
  "air-knit, lace-up V-neck collar with cord, drop shoulders, contrast sleeve stripes, "
  "reinforced elbow panels, straight hem. Colour: deep charcoal black with cream sleeve stripes."),
 ("FGA-SET-017","tracksuit","A two-piece tracksuit, full-length front view, full-zip track "
  "jacket with stand collar and contrast side taping, matching tapered track pants with side "
  "taping, poly tricot with soft sheen. Colour: deep charcoal black with cream side tape."),
 ("FGA-SET-018","fleece-matching-set","A matching heavyweight fleece set, full-length front "
  "view, crewneck sweatshirt and matching jogger with elasticated cuffs, heavy loopback fleece, "
  "ribbed trims. Colour: deep charcoal black."),
 ("FGA-ACC-019","graduation-stole","A graduation stole laid flat and symmetrical, V-shaped, "
  "lustrous polyester satin, clean mitred V point at centre back, both front panels fully "
  "visible and completely blank, finished edges. Colour: deep charcoal black satin with "
  "tonal black edge piping."),
 ("FGA-ACC-020","snapback-cap","A six-panel snapback cap, three-quarter front view, structured "
  "flat brim, cotton twill front panels, poly mesh rear panels, plastic snap closure at back, "
  "tonal stitched eyelets, blank front panel. Colour: deep charcoal black with black mesh."),
 ("FGA-ACC-021","bucket-hat","A cotton twill bucket hat, three-quarter view, soft downward "
  "brim, four-panel crown with stitched eyelets, topstitched brim rows. Colour: deep "
  "charcoal black."),
 ("FGA-BAG-022","tote-bag","A heavy cotton canvas tote bag standing upright, front view, "
  "long shoulder handles, reinforced bar-tack handle joins, flat bottom gusset, blank front "
  "panel. Colour: natural ecru canvas with deep charcoal black webbing handles."),
 ("FGA-BAG-023","duffel-bag","A barrel duffel bag, three-quarter front view, 600D poly body, "
  "full-length top zip, webbing carry handles with wrap, detachable shoulder strap, end "
  "pocket, blank side panel. Colour: deep charcoal black with gunmetal hardware."),
 ("FGA-ACC-024","custom-patches","A flat-lay arrangement of four blank garment patches on a "
  "light grey surface, overhead view: one fluffy chenille patch in a plain shield shape, one "
  "dense satin-stitch embroidered patch with merrowed border in a circle, one woven patch in a "
  "rectangle, one debossed leather patch. All completely blank with no lettering or symbols. "
  "Colours: charcoal black, cream and old gold."),
]

def main():
    client = genai.Client(vertexai=True, project="storehouse360", location="global")
    man = json.loads(MAN.read_text(encoding="utf-8")) if MAN.exists() else {"assets":[]}
    done = {a["file"] for a in man["assets"]}
    spent = sum(a.get("cost_usd",0) for a in man["assets"])
    ok=skip=fail=0
    for sku, slug, prompt in JOBS:
        fname = f"{slug}-hero.png"; dest = OUT/fname
        if dest.exists() and fname in done:
            skip+=1; continue
        if spent + PRICE["2K"] > BUDGET:
            print(f"BUDGET STOP at ${spent:.2f} of ${BUDGET:.2f}"); break
        got=False
        for attempt in range(3):
            try:
                r = client.models.generate_content(
                    model="gemini-3.1-flash-image", contents=f"{prompt} {STYLE}",
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        image_config=types.ImageConfig(aspect_ratio="4:5", image_size="2K")))
                blob=None
                for p in r.candidates[0].content.parts:
                    if getattr(p,"inline_data",None) and p.inline_data.data:
                        blob=p.inline_data.data; break
                if not blob: raise RuntimeError("no image part")
                dest.write_bytes(blob); spent += PRICE["2K"]
                man["assets"].append({"sku":sku,"slug":slug,"view":"hero","file":fname,
                    "path":f"/images/greek/{fname}","model":"gemini-3.1-flash-image",
                    "resolution":"2K","bytes":len(blob),"cost_usd":PRICE["2K"],
                    "colourway":"brand_neutral","licensing":"unbranded_safe_to_publish",
                    "qa_status":"pending","approved":False,
                    "generated":time.strftime("%Y-%m-%dT%H:%M:%S")})
                print(f"OK   {slug}  {len(blob)//1024} KB  (${spent:.2f})",flush=True)
                ok+=1; got=True; break
            except Exception as e:
                print(f"  .. {slug} attempt {attempt+1}: {str(e)[:100]}",flush=True)
                time.sleep(6*(attempt+1))
        if not got:
            fail+=1; print(f"FAIL {slug}",flush=True)
        MAN.write_text(json.dumps(man,indent=2),encoding="utf-8")
        time.sleep(PACE)
    MAN.write_text(json.dumps(man,indent=2),encoding="utf-8")
    print(f"\nDONE ok={ok} skipped={skip} failed={fail} spent=${spent:.2f}")

if __name__=="__main__":
    main()
