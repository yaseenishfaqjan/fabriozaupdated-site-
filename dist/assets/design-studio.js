/* ==========================================================================
   FABRIOZA Design Studio
   A buyer configures a real garment - fabric, weight, colour, artwork,
   a decoration PER PLACEMENT, trims, packaging, services and a size
   breakdown - and a spec sheet builds itself as they go. They send that
   spec; we quote the exact thing they configured.

   The product / technique / placement / fabric data and the PHOTO_BOX
   geometry below are carried over verbatim from the previous studio. They
   were measured against the real garment photographs; nothing here re-derives
   them. PHOTO_BOX is in the 400x440 space of the stage, so every coordinate
   maps to a percentage by /400 and /440.

   Honesty rule for this file: the stage shows an APPROXIMATION of a finish,
   never a production proof. The UI says so. Do not add copy that implies the
   on-screen render is what the press will output.
   ========================================================================== */
(function(){
"use strict";

var D = {"products":[{"slug":"classic-tee","name":"Classic t-shirt","shape":"tee"},{"slug":"oversized-tee","name":"Oversized boxy t-shirt","shape":"tee"},{"slug":"pullover-hoodie","name":"Pullover hoodie","shape":"hoodie"},{"slug":"zip-hoodie","name":"Zip hoodie","shape":"zip-hoodie"},{"slug":"crew-sweatshirt","name":"Crew sweatshirt","shape":"sweatshirt"},{"slug":"polo-shirt","name":"Polo shirt","shape":"polo"},{"slug":"leavers-hoodie","name":"Leavers hoodie","shape":"hoodie"},{"slug":"quarter-zip-sweatshirt","name":"Quarter-zip sweatshirt","shape":"sweatshirt"},{"slug":"varsity-jacket","name":"Varsity jacket","shape":"jacket"},{"slug":"fleece-lined-jacket","name":"Fleece-lined jacket","shape":"jacket"},{"slug":"club-tracksuit","name":"Tracksuit","shape":"tracksuit"},{"slug":"tapered-joggers","name":"Tapered joggers","shape":"joggers"},{"slug":"open-hem-joggers","name":"Open-hem joggers","shape":"joggers"},{"slug":"long-sleeve-tee","name":"Long-sleeve t-shirt","shape":"tee"},{"slug":"show-shirt","name":"Competition show shirt","shape":"show-shirt"},{"slug":"riding-breeches","name":"Riding tights / breeches","shape":"breeches"},{"slug":"club-softshell","name":"Club softshell jacket","shape":"softshell"},{"slug":"base-layer","name":"Technical base layer","shape":"base-layer"}],"techniques":[{"slug":"embroidery","name":"Embroidery","what":"Your logo is stitched into the garment with thread on a computerised embroidery machine. The design is first converted into a stitch file (called digitising).","best":"Logos, crests and small text on hoodies, sweatshirts and jackets. It looks premium and lasts as long as the garment.","limits":"Very fine detail and tiny text (roughly under 5 mm tall) can blur. Gradients and photographs cannot be stitched. Large areas get heavy and stiff.","visual":"stitch","poly":0},{"slug":"3d-puff-embroidery","name":"3D puff embroidery","what":"Embroidery stitched over a foam layer, so the design stands up from the fabric with a raised, rounded edge.","best":"Bold logos, initials and simple shapes on the front of hoodies, sweatshirts and jackets.","limits":"Needs bold, simple shapes with thick strokes. Thin lines and small text do not puff well. Not suited to large back designs.","visual":"puff","poly":0},{"slug":"sublimation","name":"Sublimation","what":"Ink is turned into a gas with heat and bonds into polyester fibres, so the print becomes part of the fabric and can run edge to edge.","best":"All-over patterns, full-colour designs and teamwear where the whole garment is the design.","limits":"Only works on light-coloured, polyester-rich fabric. It does not work on cotton fleece or dark garments.","visual":"allover","poly":1},{"slug":"dtf","name":"DTF (direct-to-film) print","what":"Your design is printed onto a film with a white base layer, then heat-pressed onto the garment.","best":"Full-colour logos on most fabrics and colours, including dark cotton fleece, at small and medium quantities.","limits":"Leaves a thin, slightly smooth layer on the fabric. Large solid areas feel less breathable than screen print.","visual":"film","poly":0},{"slug":"dtg","name":"DTG (direct-to-garment) print","what":"An inkjet printer prints the design straight into the fabric, a bit like a paper printer.","best":"Detailed, full-colour artwork and photographic designs on cotton-rich garments.","limits":"Best on high-cotton fabric. Colours can look softer on dark garments, and it is slower for large runs.","visual":"soft","poly":0},{"slug":"screen-printing","name":"Screen printing","what":"Ink is pushed through a fine mesh screen, one screen per colour, onto the garment.","best":"Larger runs of the same design with a few solid colours. Durable and good value at volume.","limits":"Each colour needs its own screen, so set-up makes small runs and many-colour designs less economical. Photographic gradients are limited.","visual":"flat","poly":0},{"slug":"high-density-print","name":"High-density print","what":"A thick screen-printing ink built up in layers to create a raised, sharp-edged print you can feel.","best":"Bold logos and lettering where you want texture without stitching.","limits":"Works best with simple shapes and few colours. Fine detail is lost as the ink builds up.","visual":"raised","poly":0},{"slug":"heat-transfer-vinyl","name":"HD / heat-transfer vinyl","what":"Coloured vinyl is cut to the shape of your design and heat-pressed onto the garment. HD vinyl is a thicker version with a raised finish.","best":"Names, numbers and simple one or two-colour logos, especially for teamwear and leavers hoodies.","limits":"Best for solid shapes and text. Very detailed or multi-colour artwork is not practical, and it can crack with heavy wear.","visual":"vinyl","poly":0},{"slug":"rhinestone","name":"Rhinestone","what":"Small glass or resin stones are laid out in the shape of your design and heat-fixed onto the garment.","best":"Eye-catching logos, dance and cheer teams, and leavers designs that need sparkle.","limits":"Designs are made of dots, so fine lines and small text are simplified. Needs gentle washing inside out.","visual":"sparkle","poly":0}],"placements":[{"slug":"left-chest","name":"Left chest","shapes":["hoodie","zip-hoodie","sweatshirt","jacket","tracksuit","tee","polo","show-shirt","softshell","base-layer"]},{"slug":"full-front","name":"Full front","shapes":["hoodie","zip-hoodie","sweatshirt","jacket","tracksuit","tee","polo","show-shirt","softshell","base-layer"]},{"slug":"back","name":"Back","shapes":["hoodie","zip-hoodie","sweatshirt","jacket","tracksuit","joggers","tee","polo","show-shirt","softshell","base-layer","breeches"]},{"slug":"sleeve","name":"Sleeve","shapes":["hoodie","zip-hoodie","sweatshirt","jacket","tracksuit","tee","polo","show-shirt","softshell","base-layer"]},{"slug":"hood","name":"Hood","shapes":["hoodie","zip-hoodie"]},{"slug":"left-leg","name":"Left leg","shapes":["joggers","breeches"]}],"colours":[{"slug":"black","name":"Black","hex":"#1b1b1d"},{"slug":"navy","name":"Navy","hex":"#1f2a44"},{"slug":"charcoal","name":"Charcoal","hex":"#3d3f44"},{"slug":"heather-grey","name":"Heather grey","hex":"#a7a9ac"},{"slug":"off-white","name":"Off-white","hex":"#efece4"},{"slug":"bottle-green","name":"Bottle green","hex":"#1f4d3a"},{"slug":"burgundy","name":"Burgundy","hex":"#6b1f2e"},{"slug":"royal-blue","name":"Royal blue","hex":"#2a52be"},{"slug":"red","name":"Red","hex":"#b3202a"},{"slug":"sand","name":"Sand","hex":"#cdb892"}],"fabrics":[{"slug":"heavyweight-cotton-fleece","name":"Heavyweight cotton fleece","poly":0},{"slug":"french-terry","name":"French terry","poly":0},{"slug":"brushed-back-fleece","name":"Brushed-back fleece","poly":0},{"slug":"poly-cotton","name":"Poly/cotton blend","poly":1},{"slug":"single-jersey","name":"Single jersey cotton","poly":0},{"slug":"combed-ring-spun","name":"Combed ring-spun cotton","poly":0},{"slug":"cotton-pique","name":"Cotton pique","poly":0},{"slug":"performance-poly","name":"Performance polyester","poly":1},{"slug":"wicking-poly-pique","name":"Wicking poly pique","poly":1},{"slug":"four-way-stretch","name":"Four-way stretch poly/spandex","poly":1},{"slug":"bonded-softshell","name":"Three-layer bonded softshell","poly":1}],"gsm":{"tee":[180,210,240,280],"polo":[200,220,240],"hoodie":[280,320,380,450],"zip-hoodie":[280,320,380,450],"sweatshirt":[280,320,380],"jacket":[280,320,380],"tracksuit":[260,300,340],"joggers":[260,300,340],"show-shirt":[150,165,180],"breeches":[240,260,280],"softshell":[280,300,320],"base-layer":[150,165,180]},"fabricByShape":{"tee":["single-jersey","combed-ring-spun","poly-cotton","performance-poly"],"polo":["cotton-pique","combed-ring-spun","poly-cotton","performance-poly"],"hoodie":["heavyweight-cotton-fleece","brushed-back-fleece","french-terry","poly-cotton"],"zip-hoodie":["heavyweight-cotton-fleece","brushed-back-fleece","french-terry","poly-cotton"],"sweatshirt":["brushed-back-fleece","french-terry","poly-cotton","heavyweight-cotton-fleece"],"jacket":["heavyweight-cotton-fleece","brushed-back-fleece","poly-cotton"],"tracksuit":["poly-cotton","brushed-back-fleece","french-terry","performance-poly"],"joggers":["brushed-back-fleece","french-terry","heavyweight-cotton-fleece","poly-cotton"],"show-shirt":["wicking-poly-pique","performance-poly","cotton-pique","poly-cotton"],"breeches":["four-way-stretch","performance-poly"],"softshell":["bonded-softshell","performance-poly"],"base-layer":["four-way-stretch","performance-poly","poly-cotton"]},"colourByShape":{"show-shirt":["off-white","navy","black","burgundy","bottle-green","royal-blue"],"breeches":["off-white","navy","black","charcoal","burgundy","sand"],"softshell":["navy","black","charcoal","burgundy","bottle-green","royal-blue"],"base-layer":["off-white","navy","black","charcoal","burgundy","bottle-green"]}};

var PHOTO_BOX={"front":{"classic-tee":{"left-chest":{"x":224.8,"y":110.3,"w":44.7,"h":44.7},"full-front":{"x":135.4,"y":114.1,"w":131.1,"h":131.1},"back":{"x":123.5,"y":85.0,"w":155.0,"h":155.0},"sleeve":{"x":61.7,"y":169.6,"w":37.2,"h":37.2},"left-leg":{"x":238.3,"y":214.2,"w":44.7,"h":44.7}},"club-tracksuit":{"left-chest":{"x":214.8,"y":60.4,"w":27.2,"h":27.2},"full-front":{"x":163.2,"y":73.4,"w":72.5,"h":72.5},"back":{"x":157.7,"y":59.0,"w":83.4,"h":83.4},"sleeve":{"x":112.4,"y":105.9,"w":21.7,"h":21.7},"left-leg":{"x":214.8,"y":281.6,"w":27.2,"h":27.2}},"crew-sweatshirt":{"left-chest":{"x":227.2,"y":111.8,"w":43.4,"h":43.4},"full-front":{"x":140.3,"y":116.9,"w":127.4,"h":127.4},"back":{"x":128.7,"y":88.2,"w":150.6,"h":150.6},"sleeve":{"x":68.6,"y":171.0,"w":36.2,"h":36.2},"left-leg":{"x":240.2,"y":215.9,"w":43.4,"h":43.4}},"fleece-lined-jacket":{"left-chest":{"x":225.9,"y":108.3,"w":42.9,"h":42.9},"full-front":{"x":140.1,"y":117.7,"w":125.8,"h":125.8},"back":{"x":128.7,"y":87.7,"w":148.7,"h":148.7},"sleeve":{"x":69.3,"y":171.9,"w":35.8,"h":35.8},"left-leg":{"x":238.8,"y":220.7,"w":42.9,"h":42.9}},"leavers-hoodie":{"left-chest":{"x":226.2,"y":100.0,"w":43.2,"h":43.2},"full-front":{"x":139.9,"y":112.4,"w":126.7,"h":126.7},"back":{"x":131.2,"y":123.4,"w":144.0,"h":144.0},"sleeve":{"x":68.6,"y":167.6,"w":36.0,"h":36.0},"hood":{"x":175.9,"y":50.0,"w":54.7,"h":54.7},"left-leg":{"x":239.2,"y":219.8,"w":43.2,"h":43.2}},"long-sleeve-tee":{"left-chest":{"x":224.5,"y":113.9,"w":44.4,"h":44.4},"full-front":{"x":135.7,"y":115.1,"w":130.2,"h":130.2},"back":{"x":123.9,"y":87.2,"w":153.9,"h":153.9},"sleeve":{"x":62.4,"y":169.7,"w":37.0,"h":37.0},"left-leg":{"x":237.8,"y":211.5,"w":44.4,"h":44.4}},"open-hem-joggers":{"back":{"x":181.7,"y":66.7,"w":37.8,"h":37.8},"left-leg":{"x":223.3,"y":207.3,"w":30.3,"h":30.3}},"oversized-tee":{"left-chest":{"x":227.8,"y":116.7,"w":48.4,"h":48.4},"full-front":{"x":131.1,"y":111.4,"w":141.9,"h":141.9},"back":{"x":118.2,"y":83.4,"w":167.6,"h":167.6},"sleeve":{"x":51.3,"y":169.7,"w":40.3,"h":40.3},"left-leg":{"x":242.3,"y":208.3,"w":48.4,"h":48.4}},"polo-shirt":{"left-chest":{"x":229.0,"y":103.5,"w":46.8,"h":46.8},"full-front":{"x":135.3,"y":108.8,"w":137.3,"h":137.3},"back":{"x":122.9,"y":78.0,"w":162.2,"h":162.2},"sleeve":{"x":58.1,"y":167.2,"w":39.0,"h":39.0},"left-leg":{"x":243.0,"y":215.4,"w":46.8,"h":46.8}},"pullover-hoodie":{"left-chest":{"x":226.4,"y":96.6,"w":47.0,"h":47.0},"full-front":{"x":132.5,"y":106.1,"w":137.8,"h":137.8},"back":{"x":123.1,"y":116.6,"w":156.6,"h":156.6},"sleeve":{"x":55.0,"y":165.4,"w":39.1,"h":39.1},"hood":{"x":171.6,"y":45.4,"w":59.5,"h":59.5},"left-leg":{"x":240.5,"y":218.0,"w":47.0,"h":47.0}},"quarter-zip-sweatshirt":{"left-chest":{"x":227.2,"y":107.3,"w":43.4,"h":43.4},"full-front":{"x":140.3,"y":115.1,"w":127.4,"h":127.4},"back":{"x":128.7,"y":85.4,"w":150.6,"h":150.6},"sleeve":{"x":68.6,"y":169.8,"w":36.2,"h":36.2},"left-leg":{"x":240.2,"y":217.5,"w":43.4,"h":43.4}},"tapered-joggers":{"back":{"x":183.7,"y":71.6,"w":35.4,"h":35.4},"left-leg":{"x":222.6,"y":208.3,"w":28.4,"h":28.4}},"varsity-jacket":{"left-chest":{"x":225.4,"y":116.4,"w":43.8,"h":43.8},"full-front":{"x":137.8,"y":120.0,"w":128.5,"h":128.5},"back":{"x":126.1,"y":91.7,"w":151.8,"h":151.8},"sleeve":{"x":65.5,"y":174.4,"w":36.5,"h":36.5},"left-leg":{"x":238.5,"y":218.2,"w":43.8,"h":43.8}},"zip-hoodie":{"left-chest":{"x":224.9,"y":99.2,"w":41.8,"h":41.8},"full-front":{"x":141.3,"y":113.6,"w":122.7,"h":122.7},"back":{"x":132.9,"y":125.2,"w":139.4,"h":139.4},"sleeve":{"x":72.2,"y":167.5,"w":34.9,"h":34.9},"hood":{"x":176.1,"y":48.6,"w":53.0,"h":53.0},"left-leg":{"x":237.5,"y":220.6,"w":41.8,"h":41.8}},"show-shirt":{"left-chest":{"x":228.5,"y":98.6,"w":48.9,"h":48.9},"full-front":{"x":130.7,"y":104.8,"w":143.3,"h":143.3},"back":{"x":117.8,"y":72.4,"w":169.3,"h":169.3},"sleeve":{"x":50.1,"y":165.9,"w":40.7,"h":40.7}},"riding-breeches":{"back":{"x":186.1,"y":79.0,"w":29.2,"h":29.2},"left-leg":{"x":218.2,"y":213.1,"w":23.4,"h":23.4}},"club-softshell":{"left-chest":{"x":227.9,"y":104.4,"w":44.0,"h":44.0},"full-front":{"x":139.9,"y":115.2,"w":129.0,"h":129.0},"back":{"x":128.3,"y":84.0,"w":152.5,"h":152.5},"sleeve":{"x":67.3,"y":171.0,"w":36.7,"h":36.7}},"base-layer":{"left-chest":{"x":225.4,"y":115.0,"w":44.1,"h":44.1},"full-front":{"x":137.1,"y":115.6,"w":129.4,"h":129.4},"back":{"x":125.4,"y":88.1,"w":153.0,"h":153.0},"sleeve":{"x":64.2,"y":169.8,"w":36.8,"h":36.8}}},"back":{"classic-tee":{"left-chest":{"x":225.6,"y":117.9,"w":42.0,"h":42.0},"full-front":{"x":141.6,"y":121.2,"w":123.2,"h":123.2},"back":{"x":130.4,"y":94.0,"w":145.6,"h":145.6},"sleeve":{"x":72.3,"y":173.2,"w":35.0,"h":35.0},"left-leg":{"x":238.2,"y":214.9,"w":42.0,"h":42.0}},"club-tracksuit":{"left-chest":{"x":215.5,"y":66.7,"w":27.4,"h":27.4},"full-front":{"x":163.5,"y":77.9,"w":73.0,"h":73.0},"back":{"x":158.1,"y":63.9,"w":83.9,"h":83.9},"sleeve":{"x":112.4,"y":110.2,"w":21.9,"h":21.9},"left-leg":{"x":215.5,"y":277.5,"w":27.4,"h":27.4}},"crew-sweatshirt":{"left-chest":{"x":225.2,"y":114.5,"w":44.6,"h":44.6},"full-front":{"x":136.0,"y":116.0,"w":130.8,"h":130.8},"back":{"x":124.2,"y":87.9,"w":154.5,"h":154.5},"sleeve":{"x":62.5,"y":170.9,"w":37.1,"h":37.1},"left-leg":{"x":238.5,"y":213.1,"w":44.6,"h":44.6}},"fleece-lined-jacket":{"left-chest":{"x":225.0,"y":113.4,"w":43.2,"h":43.2},"full-front":{"x":138.7,"y":118.1,"w":126.7,"h":126.7},"back":{"x":127.1,"y":89.7,"w":149.8,"h":149.8},"sleeve":{"x":67.4,"y":171.9,"w":36.0,"h":36.0},"left-leg":{"x":238.0,"y":216.2,"w":43.2,"h":43.2}},"leavers-hoodie":{"left-chest":{"x":224.4,"y":102.6,"w":41.0,"h":41.0},"full-front":{"x":142.5,"y":115.5,"w":120.2,"h":120.2},"back":{"x":134.3,"y":126.3,"w":136.6,"h":136.6},"sleeve":{"x":74.9,"y":168.0,"w":34.1,"h":34.1},"hood":{"x":176.7,"y":54.2,"w":51.9,"h":51.9},"left-leg":{"x":236.7,"y":218.7,"w":41.0,"h":41.0}},"long-sleeve-tee":{"left-chest":{"x":226.7,"y":120.3,"w":43.3,"h":43.3},"full-front":{"x":140.1,"y":121.5,"w":127.1,"h":127.1},"back":{"x":128.5,"y":94.3,"w":150.2,"h":150.2},"sleeve":{"x":68.6,"y":174.9,"w":36.1,"h":36.1},"left-leg":{"x":239.7,"y":215.7,"w":43.3,"h":43.3}},"open-hem-joggers":{"back":{"x":184.4,"y":75.2,"w":33.2,"h":33.2},"left-leg":{"x":220.9,"y":211.1,"w":26.6,"h":26.6}},"oversized-tee":{"left-chest":{"x":227.6,"y":117.4,"w":47.3,"h":47.3},"full-front":{"x":133.0,"y":113.8,"w":138.7,"h":138.7},"back":{"x":120.4,"y":85.9,"w":163.9,"h":163.9},"sleeve":{"x":55.0,"y":171.1,"w":39.4,"h":39.4},"left-leg":{"x":241.8,"y":210.6,"w":47.3,"h":47.3}},"polo-shirt":{"left-chest":{"x":227.2,"y":108.1,"w":44.3,"h":44.3},"full-front":{"x":138.6,"y":113.4,"w":129.9,"h":129.9},"back":{"x":126.8,"y":84.1,"w":153.5,"h":153.5},"sleeve":{"x":65.6,"y":168.6,"w":36.9,"h":36.9},"left-leg":{"x":240.5,"y":214.4,"w":44.3,"h":44.3}},"pullover-hoodie":{"left-chest":{"x":223.2,"y":101.4,"w":42.0,"h":42.0},"full-front":{"x":139.2,"y":114.1,"w":123.2,"h":123.2},"back":{"x":130.8,"y":125.1,"w":140.0,"h":140.0},"sleeve":{"x":69.9,"y":167.9,"w":35.0,"h":35.0},"hood":{"x":174.2,"y":52.2,"w":53.2,"h":53.2},"left-leg":{"x":235.8,"y":219.4,"w":42.0,"h":42.0}},"quarter-zip-sweatshirt":{"left-chest":{"x":227.4,"y":107.9,"w":44.5,"h":44.5},"full-front":{"x":138.3,"y":114.2,"w":130.6,"h":130.6},"back":{"x":126.5,"y":84.4,"w":154.3,"h":154.3},"sleeve":{"x":64.8,"y":169.9,"w":37.1,"h":37.1},"left-leg":{"x":240.7,"y":217.0,"w":44.5,"h":44.5}},"tapered-joggers":{"back":{"x":186.1,"y":82.8,"w":30.6,"h":30.6},"left-leg":{"x":219.8,"y":211.7,"w":24.5,"h":24.5}},"varsity-jacket":{"left-chest":{"x":228.9,"y":120.8,"w":41.8,"h":41.8},"full-front":{"x":145.3,"y":121.7,"w":122.7,"h":122.7},"back":{"x":134.1,"y":95.5,"w":145.0,"h":145.0},"sleeve":{"x":76.2,"y":173.1,"w":34.9,"h":34.9},"left-leg":{"x":241.5,"y":212.1,"w":41.8,"h":41.8}},"zip-hoodie":{"left-chest":{"x":222.6,"y":107.8,"w":37.9,"h":37.9},"full-front":{"x":146.8,"y":122.6,"w":111.2,"h":111.2},"back":{"x":139.2,"y":133.8,"w":126.4,"h":126.4},"sleeve":{"x":84.2,"y":171.8,"w":31.6,"h":31.6},"hood":{"x":178.4,"y":60.6,"w":48.0,"h":48.0},"left-leg":{"x":234.0,"y":221.7,"w":37.9,"h":37.9}},"show-shirt":{"left-chest":{"x":228.8,"y":98.5,"w":49.0,"h":49.0},"full-front":{"x":130.9,"y":104.8,"w":143.5,"h":143.5},"back":{"x":117.8,"y":72.3,"w":169.6,"h":169.6},"sleeve":{"x":50.2,"y":165.8,"w":40.8,"h":40.8}},"riding-breeches":{"back":{"x":186.3,"y":78.9,"w":29.1,"h":29.1},"left-leg":{"x":218.4,"y":212.7,"w":23.3,"h":23.3}},"club-softshell":{"left-chest":{"x":227.5,"y":103.6,"w":43.8,"h":43.8},"full-front":{"x":140.0,"y":114.3,"w":128.5,"h":128.5},"back":{"x":128.3,"y":83.4,"w":151.9,"h":151.9},"sleeve":{"x":67.7,"y":169.9,"w":36.5,"h":36.5}},"base-layer":{"left-chest":{"x":225.3,"y":115.0,"w":44.1,"h":44.1},"full-front":{"x":137.1,"y":115.6,"w":129.5,"h":129.5},"back":{"x":125.3,"y":88.1,"w":153.0,"h":153.0},"sleeve":{"x":64.3,"y":169.8,"w":36.8,"h":36.8}}}};

/* ---- Which garments sit under which tab. All 18 are reachable. ---- */
var CATEGORIES = [
 {key:"tops",    name:"Tops",            items:["classic-tee","oversized-tee","long-sleeve-tee","polo-shirt","crew-sweatshirt","pullover-hoodie","zip-hoodie","leavers-hoodie","quarter-zip-sweatshirt"]},
 {key:"bottoms", name:"Bottoms & sets",  items:["tapered-joggers","open-hem-joggers","club-tracksuit"]},
 {key:"outer",   name:"Outerwear",       items:["varsity-jacket","fleece-lined-jacket","club-softshell"]},
 {key:"equest",  name:"Equestrian",      items:["show-shirt","riding-breeches","base-layer"]}
];

/* ---- Trims and packaging.
   Every item here is something the site already states we make - woven
   labels, hang tags, care labels, poly bags, tissue paper, barcode
   stickers and the rest. Nothing on this list is aspirational. Do not add
   a trim to this array before the site says we supply it. ---- */
var TRIMS = [
 {group:"Labels & tags", items:[
   {slug:"woven-neck",    name:"Woven neck labels"},
   {slug:"printed-neck",  name:"Printed neck labels (tagless)"},
   {slug:"main-size",     name:"Main + size labels"},
   {slug:"care-labels",   name:"Care labels"},
   {slug:"hang-tags",     name:"Hang tags"},
   {slug:"swing-string",  name:"Custom swing tag string"}
 ]},
 {group:"Packaging", items:[
   {slug:"poly-bags",     name:"Branded poly bags"},
   {slug:"custom-boxes",  name:"Custom boxes"},
   {slug:"tissue",        name:"Tissue paper & stickers"},
   {slug:"barcode",       name:"Barcode / UPC stickers"}
 ]}
];

var SERVICES = [
 {slug:"sample-first", name:"I need a sample first"},
 {slug:"bulk",         name:"Order bulk production"},
 {slug:"tech-pack",    name:"Help with design / tech pack"},
 {slug:"blanks",       name:"Blank garments (no decoration)"}
];

var SIZES = ["XS","S","M","L","XL","2XL","3XL"];
var MOQ = 20;                       /* the site's stated minimum, everywhere */
var WA  = "923124815601";           /* +92 312 4815601 */

/* A placement lives on one side of the garment. The stage shows the spots
   for the side being viewed, so this decides what you see when you flip. */
var SIDE_OF = {"left-chest":"front","full-front":"front","sleeve":"front",
               "hood":"back","back":"back","left-leg":"front"};

function sideOf(slug){ return SIDE_OF[slug] || "front"; }

/* ========================= tiny helpers ========================= */
function $(s,r){ return (r||document).querySelector(s); }
function el(tag,cls,txt){ var n=document.createElement(tag); if(cls) n.className=cls;
  if(txt!=null) n.textContent=txt; return n; }
function bySlug(list,slug){ for(var i=0;i<list.length;i++) if(list[i].slug===slug) return list[i]; return null; }
function esc(s){ return String(s==null?"":s); }

/* ========================= state ========================= */
var S = {
  product : bySlug(D.products,"pullover-hoodie") || D.products[0],
  cat     : "tops",
  fabric  : null,
  gsm     : null,
  colour  : null,
  art     : { kind:"none", src:null, name:"", text:"", ink:"#f2f3f4", scale:100, rot:0 },
  spots   : [],                 /* [{placement:slug, technique:slug}] */
  trims   : [],
  services: [],
  sizes   : {},
  view    : "front",
  zoom    : false
};
SIZES.forEach(function(z){ S.sizes[z]=0; });

/* ========================= derived ========================= */
/* Garments we have a real 3D mesh for. Module scope on purpose: renderGarment
   reads it to label the button and init() reads it to open the viewer, and the
   two live in different functions. Declared inside init() it was invisible to
   renderGarment, whose `typeof MODELS` guard then quietly failed closed - the
   button kept saying "360 spin" over a garment that had a model. */
var MODELS = {
  "classic-tee": "/models/classic-tee.glb",
  "club-softshell": "/models/club-softshell.glb",
  "club-tracksuit": "/models/club-tracksuit.glb",
  "crew-sweatshirt": "/models/crew-sweatshirt.glb",
  "fleece-lined-jacket": "/models/fleece-lined-jacket.glb",
  "leavers-hoodie": "/models/leavers-hoodie.glb",
  "long-sleeve-tee": "/models/long-sleeve-tee.glb",
  "open-hem-joggers": "/models/open-hem-joggers.glb",
  "oversized-tee": "/models/oversized-tee.glb",
  "polo-shirt": "/models/polo-shirt.glb",
  "pullover-hoodie": "/models/pullover-hoodie.glb",
  "quarter-zip-sweatshirt": "/models/quarter-zip-sweatshirt.glb",
  "tapered-joggers": "/models/tapered-joggers.glb",
  "varsity-jacket": "/models/varsity-jacket.glb",
  "zip-hoodie": "/models/zip-hoodie.glb"
};

function shape(){ return S.product.shape; }
function coloursFor(){
  var only = D.colourByShape && D.colourByShape[S.product.slug];
  if(!only) only = D.colourByShape && D.colourByShape[shape()];
  if(!only) return D.colours.slice();
  return only.map(function(s){ return bySlug(D.colours,s); }).filter(Boolean);
}
function fabricsFor(){
  var only = D.fabricByShape && D.fabricByShape[shape()];
  if(!only) return D.fabrics.slice();
  return only.map(function(s){ return bySlug(D.fabrics,s); }).filter(Boolean);
}
function gsmFor(){ return (D.gsm && D.gsm[shape()]) || [180,220,280,320]; }
function placementsFor(){
  return D.placements.filter(function(p){
    return !p.shapes || p.shapes.indexOf(shape())>=0;
  });
}
function imgFor(view){
  return "/images/design/"+S.product.slug+"--"+(S.colour?S.colour.slug:"black")
       + (view==="back" ? "--back" : "") + ".webp";
}
/* The measured artwork box for one placement on one side, as percentages of
   the 400x440 stage. Falls back the same way the old studio did. */
function boxFor(placementSlug, view){
  var pm = (PHOTO_BOX[view]||PHOTO_BOX.front)[S.product.slug]
        || PHOTO_BOX.front["pullover-hoodie"];
  var b = pm[placementSlug] || pm["full-front"] || pm["back"] || {x:150,y:150,w:100,h:100};
  return b;
}

/* Keep the selection legal when the garment changes: a colour, fabric or
   placement that does not exist for the new shape must not survive. Silently
   carrying one over is how a spec ends up describing a garment we cannot make. */
function reconcile(){
  var cs = coloursFor();
  if(!S.colour || !bySlug(cs, S.colour.slug)) S.colour = cs[0] || D.colours[0];
  var fs = fabricsFor();
  if(!S.fabric || !bySlug(fs, S.fabric.slug)) S.fabric = fs[0] || D.fabrics[0];
  var gs = gsmFor();
  if(gs.indexOf(S.gsm)<0) S.gsm = gs[Math.min(1,gs.length-1)];
  var legal = placementsFor().map(function(p){ return p.slug; });
  S.spots = S.spots.filter(function(sp){ return legal.indexOf(sp.placement)>=0; });
  /* A spot the buyer never touched follows the garment - embroidery on a
     hoodie chest becomes screen print on a tee chest. One they chose
     themselves is theirs and is left alone. */
  S.spots.forEach(function(sp){
    if(sp.auto) sp.technique = defaultTechnique(shape(), sp.placement);
  });
}

/* ================= which decoration a spot starts on =================
   Every rule below is taken from the `best` and `limits` copy already in
   D.techniques, not from an opinion formed here. Where that copy names a
   combination, this follows it; where it does not, the default is the one
   that is safe at volume. The buyer can change any spot in one click, and
   once they do, their choice sticks (see `auto` on a spot).

   A small mark and a full front are not the same job. Defaulting all five
   spots to Embroidery - which is what this did before - printed the same
   paragraph five times and recommended stitching for a full back.         */

var SMALL_SPOT   = {"left-chest":1,"sleeve":1,"hood":1,"left-leg":1};
/* Garments whose fabric takes a needle well: fleece, wovens, pique. */
var STITCHABLE   = {"hoodie":1,"zip-hoodie":1,"sweatshirt":1,"jacket":1,"softshell":1,
                    "tracksuit":1,"joggers":1,"polo":1,"show-shirt":1};
/* Four-way stretch. Dense stitching fights the stretch, so these start on
   vinyl, which D.techniques itself calls out for "names, numbers and simple
   one or two-colour logos, especially for teamwear". */
var STRETCH      = {"breeches":1,"base-layer":1};

function defaultTechnique(shape, placement){
  if(STRETCH[shape]) return "heat-transfer-vinyl";
  if(SMALL_SPOT[placement]) return STITCHABLE[shape] ? "embroidery" : "screen-printing";
  /* Large areas. Puff is named in its own copy as best for "the front of
     hoodies, sweatshirts and jackets" - and its limits say it is "not
     suited to large back designs", so it is never the default on a back. */
  if(placement==="full-front" &&
     (shape==="hoodie"||shape==="zip-hoodie"||shape==="sweatshirt"||shape==="jacket"))
    return "3d-puff-embroidery";
  return "screen-printing";
}

/* ================= does this choice fit the garment? =================
   Only conflicts the technique's own `limits` text states. Nothing is
   inferred, because a warning the data does not support is worse than no
   warning: it teaches the buyer to ignore the ones that are real.         */
function relLuminance(hex){
  var m=/^#?([0-9a-f]{6})$/i.exec(hex||""); if(!m) return 1;
  var n=parseInt(m[1],16), c=[(n>>16&255)/255,(n>>8&255)/255,(n&255)/255];
  c=c.map(function(v){ return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055,2.4); });
  return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2];
}
function spotWarning(sp){
  var t=bySlug(D.techniques, sp.technique); if(!t) return "";
  var fab=S.fabric, col=S.colour;
  if(sp.technique==="sublimation"){
    if(fab && !fab.poly)
      return "Sublimation only bonds into polyester. " + fab.name + " will not take it \u2014 we would quote DTF instead.";
    if(col && relLuminance(col.hex) < 0.6)
      return "Sublimation cannot print lighter than the garment, so it does not work on " + col.name + ". It needs a light, polyester-rich base.";
  }
  if(sp.technique==="dtg" && fab && fab.poly)
    return "DTG is best on high-cotton fabric. On " + fab.name + " the colours sit softer \u2014 DTF holds up better.";
  if(sp.technique==="3d-puff-embroidery" && sp.placement==="back")
    return "Puff is not suited to large back designs \u2014 it gets heavy and stiff. Screen print or DTF is the usual answer for a back.";
  return "";
}

/* ========================= stage ========================= */
function renderStage(){
  var stage = $("#dsStage"); if(!stage) return;
  var inner = $("#dsStageInner");
  inner.innerHTML = "";

  var img = el("img","ds-garment");
  img.src = imgFor(S.view);
  img.alt = S.product.name + ", " + (S.colour?S.colour.name:"") + ", "
          + (S.view==="back"?"back":"front") + " view";
  img.loading = "eager"; img.decoding = "async";
  inner.appendChild(img);

  /* Only the spots on the side being viewed. */
  S.spots.filter(function(sp){ return sideOf(sp.placement)===S.view; })
         .forEach(function(sp){ inner.appendChild(artNode(sp)); });

  fitAll(inner);

  $("#dsViewBadge").textContent = (S.view==="back" ? "Back" : "Front");
  $("#dsNameBadge").textContent = S.product.name;
  stage.classList.toggle("is-zoom", !!S.zoom);
  var bk = $("#dsFlip");
  if(bk){ bk.setAttribute("aria-pressed", S.view==="back" ? "true":"false");
          bk.lastChild.textContent = S.view==="back" ? "Show front" : "Show back"; }
  var zm = $("#dsZoom");
  if(zm) zm.setAttribute("aria-pressed", S.zoom ? "true":"false");
}

/* Size typed artwork to its box by BINARY SEARCH, not by shrinking.

   Two earlier attempts failed in opposite directions and both looked
   plausible in code. Estimating from character counts split a left chest
   into "YOUR BRAN / D", because the fallback face is wider than the
   estimate assumed and which face you get depends on the viewer's machine.
   Replacing that with a shrink-by-8% loop then rendered a 154px full-front
   print at 5px: a one-way loop can only go down, so it walked past the
   right answer and stopped on the iteration guard.

   A search converges on the largest size that fits, from either side, in a
   fixed number of steps. Measure, never predict.                          */
function fitOne(box, t){
  var bw = box.clientWidth, bh = box.clientHeight;
  if(!bw || !bh) return;
  var lo = 4, hi = Math.max(8, bh * 1.2), best = lo;
  for(var i=0;i<9;i++){
    var mid = (lo+hi)/2;
    t.style.fontSize = mid + "px";
    if(t.scrollWidth <= bw + 0.5 && t.scrollHeight <= bh + 0.5){ best = mid; lo = mid; }
    else hi = mid;
  }
  t.style.fontSize = best + "px";
}
function fitAll(root){
  [].slice.call(root.querySelectorAll(".ds-art")).forEach(function(n){
    if(n._fit) fitOne(n, n._fit);
  });
}

function artNode(sp){
  var b = boxFor(sp.placement, S.view);
  var k = (S.art.scale||100)/100;
  var w = b.w*k, h = b.h*k;
  var cx = b.x + b.w/2, cy = b.y + b.h/2;      /* grow from the centre */
  var n = el("div","ds-art");
  var tech = bySlug(D.techniques, sp.technique);
  n.setAttribute("data-fin", tech ? (tech.visual||"flat") : "flat");
  n.style.left   = ((cx-w/2)/400*100)+"%";
  n.style.top    = ((cy-h/2)/440*100)+"%";
  n.style.width  = (w/400*100)+"%";
  n.style.height = (h/440*100)+"%";
  var rot = (S.art.rot||0) + (b.rot||0);
  if(rot) n.style.transform = "rotate("+rot+"deg)";

  if(S.art.kind==="file" && S.art.src){
    var i = el("img"); i.src = S.art.src; i.alt = ""; n.appendChild(i);
  } else if(S.art.kind==="text" && S.art.text){
    var t = el("div","ds-art-text", S.art.text);
    t.style.color = S.art.ink;
    t.style.height = "100%";          /* measure against the box, not the line */
    t.style.display = "flex";
    t.style.alignItems = "center";
    t.style.justifyContent = "center";
    /* Start from an estimate, then MEASURE. Guessing from character counts
       broke a left chest into "YOUR BRAN / D": the fallback face is wider
       than the estimate assumed, and which face you get depends on the
       viewer's machine. Measuring is the only thing that holds on all of
       them - fitText() runs once the node is in the document. */
    var longest = S.art.text.split(/\s+/).reduce(function(a,w2){ return Math.max(a,w2.length); },1);
    t.style.fontSize = Math.max(7, Math.min(34, (w*1.65)/Math.max(4,longest))) + "px";
    n.appendChild(t);
    n._fit = t;
  } else {
    /* nothing uploaded or typed yet: show where it would land */
    n.style.border = "1.5px dashed rgba(255,255,255,.45)";
    n.style.borderRadius = "6px";
  }
  return n;
}

/* ========================= 01 garment ========================= */
function renderGarment(){
  /* switching garment while the 3D panel is open would leave the WRONG model
     sitting over the new garment's photo */
  var open = document.getElementById("ds3d");
  if(open && open.parentNode) open.parentNode.removeChild(open);
  /* "360 spin" turns two photographs; "3D view" opens a real mesh. Calling
     both the same thing would overstate what most garments actually do. */
  var sp = document.getElementById("dsSpin");
  if(sp){
    var real = !!MODELS[S.product.slug] &&
               !!(window.WebGLRenderingContext && (function(){
                 try{ var c=document.createElement("canvas");
                      return c.getContext("webgl")||c.getContext("experimental-webgl"); }
                 catch(e){ return false; }
               })());
    sp.textContent = real ? "\u25c9 3D view" : "\u21bb 360\u00b0 spin";
    sp.title = real ? "Open the 3D model and turn it by hand"
                    : "Turn the garment to its other side";
  }
  var tabs = $("#dsCatTabs"); tabs.innerHTML = "";
  CATEGORIES.forEach(function(c){
    var b = el("button","ds-chip ds-chip--tab", c.name);
    b.type="button"; b.setAttribute("role","tab");
    b.setAttribute("aria-selected", c.key===S.cat ? "true":"false");
    b.onclick = function(){ S.cat=c.key; renderGarment(); };
    tabs.appendChild(b);
  });
  var wrap = $("#dsCards"); wrap.innerHTML = "";
  var cat = CATEGORIES.filter(function(c){ return c.key===S.cat; })[0] || CATEGORIES[0];
  cat.items.forEach(function(slug){
    var p = bySlug(D.products, slug); if(!p) return;
    var b = el("button","ds-card"); b.type="button";
    b.setAttribute("aria-pressed", p.slug===S.product.slug ? "true":"false");
    var i = el("img");
    i.src = "/images/design/"+p.slug+"--"+(S.colour?S.colour.slug:"black")+".webp";
    i.alt = p.name; i.loading="lazy"; i.decoding="async";
    b.appendChild(i); b.appendChild(el("span",null,p.name));
    b.onclick = function(){
      S.product = p; reconcile();
      /* A spot that is no longer legal was dropped; if the viewed side now has
         nothing on it, fall back to the front so the stage is never confusing. */
      if(S.view==="back" && !S.spots.some(function(sp){ return sideOf(sp.placement)==="back"; })) S.view="front";
      renderAll();
    };
    wrap.appendChild(b);
  });
  $("#dsGarmentCount").textContent = D.products.length + " styles";
}

/* ========================= 02 fabric ========================= */
function renderFabric(){
  var sel = $("#dsFabric"); sel.innerHTML = "";
  fabricsFor().forEach(function(f){
    var o = el("option",null,f.name); o.value=f.slug;
    if(S.fabric && f.slug===S.fabric.slug) o.selected = true;
    sel.appendChild(o);
  });
  var g = $("#dsGsm"); g.innerHTML = "";
  gsmFor().forEach(function(v){
    var o = el("option",null,v+" gsm"); o.value=v;
    if(v===S.gsm) o.selected = true;
    g.appendChild(o);
  });
}

/* ========================= 03 colour ========================= */
function renderColour(){
  var wrap = $("#dsSwatches"); wrap.innerHTML = "";
  coloursFor().forEach(function(c){
    var b = el("button","ds-sw"); b.type="button";
    b.style.background = c.hex;
    b.title = c.name;
    b.setAttribute("aria-label", c.name);
    b.setAttribute("aria-pressed", S.colour && c.slug===S.colour.slug ? "true":"false");
    b.onclick = function(){ S.colour=c; renderAll(); };
    wrap.appendChild(b);
  });
  $("#dsColourName").textContent = S.colour ? (S.colour.name+"  "+S.colour.hex) : "";
}

/* ========================= 05 placement + per-spot decoration ========= */
function renderPlacements(){
  var wrap = $("#dsPlaceChips"); wrap.innerHTML = "";
  placementsFor().forEach(function(p){
    var on = S.spots.some(function(sp){ return sp.placement===p.slug; });
    var b = el("button","ds-chip", p.name); b.type="button";
    b.setAttribute("aria-pressed", on ? "true":"false");
    b.onclick = function(){
      if(on){ S.spots = S.spots.filter(function(sp){ return sp.placement!==p.slug; }); }
      else  { S.spots.push({ placement:p.slug, technique:defaultTechnique(shape(), p.slug), auto:true }); }
      /* Show the side the buyer just acted on - otherwise adding a back print
         appears to do nothing at all. */
      if(!on) S.view = sideOf(p.slug);
      renderAll();
    };
    wrap.appendChild(b);
  });

  var list = $("#dsSpots"); list.innerHTML = "";
  if(!S.spots.length){
    list.appendChild(el("p","ds-empty","Pick one or more places above. Each one gets its own decoration method."));
    return;
  }
  /* A garment whose spots share one method printed the SAME paragraph once per
     spot - three identical blocks on a tee, which reads as broken software.
     The description belongs to the METHOD, so it is stated on the first spot
     that uses it and referred to afterwards. Warnings stay per spot: a warning
     is about THIS placement, not about the method in general. */
  var described = {};
  S.spots.forEach(function(sp){
    var p = bySlug(D.placements, sp.placement);
    var row = el("div","ds-spot");
    var top = el("div","ds-spot-top");
    top.appendChild(el("span","ds-spot-name", p ? p.name : sp.placement));
    top.appendChild(el("span","ds-spot-side", sideOf(sp.placement)));
    var sel = el("select");
    sel.setAttribute("aria-label","Decoration for "+(p?p.name:sp.placement));
    D.techniques.forEach(function(t){
      var o = el("option",null,t.name); o.value=t.slug;
      if(t.slug===sp.technique) o.selected=true;
      sel.appendChild(o);
    });
    sel.onchange = function(){ sp.technique = sel.value; sp.auto = false; renderAll(); };
    top.appendChild(sel);
    row.appendChild(top);
    var t = bySlug(D.techniques, sp.technique);
    if(t && !described[t.slug]){
      row.appendChild(el("p","ds-spot-why", t.best || t.what));
      described[t.slug] = p ? p.name : sp.placement;
    } else if(t){
      row.appendChild(el("p","ds-spot-same", "Same method as " + described[t.slug] + "."));
    }
    var warn = spotWarning(sp);
    if(warn) row.appendChild(el("p","ds-spot-warn", warn));
    list.appendChild(row);
  });
}

/* ========================= 06 trims / 07 services ========================= */
function renderTrims(){
  var wrap = $("#dsTrims"); wrap.innerHTML = "";
  TRIMS.forEach(function(g){
    wrap.appendChild(el("p","ds-sub", g.group));
    var row = el("div","ds-chips");
    g.items.forEach(function(it){
      var on = S.trims.indexOf(it.slug)>=0;
      var b = el("button","ds-chip", it.name); b.type="button";
      b.setAttribute("aria-pressed", on?"true":"false");
      b.onclick = function(){
        if(on) S.trims.splice(S.trims.indexOf(it.slug),1); else S.trims.push(it.slug);
        renderTrims(); renderSpec();
      };
      row.appendChild(b);
    });
    wrap.appendChild(row);
  });
}
function renderServices(){
  var wrap = $("#dsServices"); wrap.innerHTML = "";
  SERVICES.forEach(function(it){
    var on = S.services.indexOf(it.slug)>=0;
    var b = el("button","ds-chip", it.name); b.type="button";
    b.setAttribute("aria-pressed", on?"true":"false");
    b.onclick = function(){
      if(on) S.services.splice(S.services.indexOf(it.slug),1); else S.services.push(it.slug);
      renderServices(); renderSpec();
    };
    wrap.appendChild(b);
  });
}

/* ========================= 08 sizes ========================= */
function totalQty(){
  return SIZES.reduce(function(a,z){ return a + (parseInt(S.sizes[z],10)||0); }, 0);
}
function renderSizes(){
  var wrap = $("#dsSizes");
  if(!wrap.childNodes.length){              /* build once; typing must not re-render */
    SIZES.forEach(function(z){
      var cell = el("div","ds-size");
      var lab = el("label", null, z); lab.setAttribute("for","dsSize-"+z);
      var inp = el("input"); inp.type="number"; inp.min="0"; inp.step="1";
      inp.id = "dsSize-"+z; inp.value = S.sizes[z] || 0;
      inp.inputMode = "numeric";
      inp.oninput = function(){
        var v = parseInt(inp.value,10); S.sizes[z] = (isNaN(v)||v<0) ? 0 : v;
        updateTotal(); renderSpec();
      };
      cell.appendChild(lab); cell.appendChild(inp); wrap.appendChild(cell);
    });
  }
  updateTotal();
}
function updateTotal(){
  var n = totalQty();
  $("#dsTotal").innerHTML = "Total pieces: <b>"+n+"</b>";
  var moq = $("#dsMoq");
  moq.textContent = (n>0 && n<MOQ)
    ? ("Our minimum is "+MOQ+" pieces per style. Send it anyway and we will tell you what is possible.")
    : "";
}

/* ========================= the spec sheet =========================
   One source for the panel, the clipboard, WhatsApp and the quote form, so
   the four can never drift. Each row is [label, plainText, htmlOrNull]. */
function specRows(){
  var rows = [];
  rows.push(["Style", S.product.name]);
  rows.push(["Fabric", (S.fabric?S.fabric.name:"-") + " · " + (S.gsm||"-") + " gsm"]);
  rows.push(["Main colour", S.colour ? (S.colour.name+" "+S.colour.hex) : "-",
             S.colour ? '<span class="ds-swdot" style="background:'+S.colour.hex+'"></span>'
                        + esc(S.colour.name) + " " + esc(S.colour.hex) : null]);

  var art = S.art.kind==="file" ? ("Uploaded file" + (S.art.name?(" · "+S.art.name):""))
          : S.art.kind==="text" ? ('Text "'+S.art.text+'" · ink '+S.art.ink)
          : "Not supplied yet";
  rows.push(["Artwork", art]);

  if(S.spots.length){
    rows.push(["Decoration", S.spots.map(function(sp){
      var p = bySlug(D.placements, sp.placement), t = bySlug(D.techniques, sp.technique);
      return (p?p.name:sp.placement) + ": " + (t?t.name:sp.technique);
    }).join("  |  ")]);
  }
  if(S.trims.length){
    var names = [];
    TRIMS.forEach(function(g){ g.items.forEach(function(it){
      if(S.trims.indexOf(it.slug)>=0) names.push(it.name); }); });
    rows.push(["Branding", names.join(", ")]);
  }
  if(S.services.length){
    rows.push(["Services", SERVICES.filter(function(it){ return S.services.indexOf(it.slug)>=0; })
      .map(function(it){ return it.name; }).join(", ")]);
  }
  var sz = SIZES.filter(function(z){ return (S.sizes[z]||0)>0; })
                .map(function(z){ return z+":"+S.sizes[z]; }).join(" ");
  if(sz) rows.push(["Sizes", sz]);
  rows.push(["Total qty", totalQty() + " pcs"]);
  return rows;
}

function renderSpec(){
  var dl = $("#dsSpecList"); dl.innerHTML = "";
  specRows().forEach(function(r){
    dl.appendChild(el("dt",null,r[0]));
    var dd = el("dd");
    if(r[2]) dd.innerHTML = r[2];
    else if(r[1]==="Not supplied yet") dd.innerHTML = '<em>Not supplied yet</em>';
    else dd.textContent = r[1];
    dl.appendChild(dd);
  });
}

function specText(){
  return "FABRIOZA - product spec\n"
       + specRows().map(function(r){
           return r[0].toUpperCase().padEnd(13," ") + r[1];
         }).join("\n")
       + "\n\nBuilt in the Fabrioza design studio: https://fabrioza.com/design";
}

/* ========================= actions ========================= */
function say(msg){
  var n = $("#dsSaid"); if(!n) return;
  n.textContent = msg;
  clearTimeout(say._t); say._t = setTimeout(function(){ n.textContent=""; }, 4000);
}

function doCopy(){
  var txt = specText();
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(txt).then(function(){ say("Spec copied."); }, fallback);
  } else fallback();
  function fallback(){
    /* Older browsers, and any view that refuses the clipboard: put the text
       somewhere the buyer can select it rather than failing silently. */
    var ta = el("textarea"); ta.value = txt;
    ta.style.cssText = "position:fixed;top:0;left:0;opacity:0";
    document.body.appendChild(ta); ta.select();
    var ok=false; try{ ok = document.execCommand("copy"); }catch(e){}
    document.body.removeChild(ta);
    say(ok ? "Spec copied." : "Could not copy here - use WhatsApp or the form below.");
  }
}

function doWhatsApp(){
  /* wa.me is the one link that works without an app-scheme handler. */
  window.open("https://wa.me/"+WA+"?text="+encodeURIComponent(specText()), "_blank", "noopener");
}

/* Hand the spec to the quote form that already exists on this page, rather
   than inventing a second way to submit. The form posts to the CRM; this
   only fills it in and moves the buyer to it. */
function doGetPrice(){
  var msg = document.getElementById("dzMessage");
  if(msg){
    var mine = specText();
    var had = msg.value.replace(/FABRIOZA - product spec[\s\S]*?fabrioza\.com\/design/,"").trim();
    msg.value = (had ? had+"\n\n" : "") + mine;
  }
  var qty = document.getElementById("dzQty");
  if(qty && totalQty()>0) qty.value = totalQty();
  var form = document.getElementById("dzForm") || document.getElementById("dsSpec");
  if(form){
    form.scrollIntoView({behavior:"smooth", block:"center"});
    var first = form.querySelector('input[type="text"],input[type="email"]');
    if(first) setTimeout(function(){ try{ first.focus({preventScroll:true}); }catch(e){ first.focus(); } }, 450);
  }
  say("Spec added to the enquiry below.");
}

/* ========================= artwork ========================= */
function wireArt(){
  var file = $("#dsLogo");
  file.onchange = function(){
    var f = file.files && file.files[0]; if(!f) return;
    if(!/^image\//.test(f.type)){ say("That is not an image file."); file.value=""; return; }
    if(f.size > 8*1024*1024){ say("That image is over 8 MB - send it with the enquiry instead."); file.value=""; return; }
    var r = new FileReader();
    r.onload = function(){
      S.art.kind="file"; S.art.src=r.result; S.art.name=f.name;
      $("#dsLogoName").textContent = f.name;
      if(!S.spots.length) S.spots.push({placement: placementsFor()[0].slug, technique: defaultTechnique(shape(), placementsFor()[0].slug), auto:true});
      renderAll();
    };
    r.onerror = function(){ say("That file could not be read."); };
    r.readAsDataURL(f);
  };
  var txt = $("#dsBrand");
  txt.oninput = function(){
    S.art.text = txt.value.slice(0,28);
    if(S.art.text){ S.art.kind="text"; S.art.src=null; }
    else if(S.art.kind==="text") S.art.kind="none";
    if(S.art.kind==="text" && !S.spots.length)
      S.spots.push({placement: placementsFor()[0].slug, technique: defaultTechnique(shape(), placementsFor()[0].slug), auto:true});
    renderPlacements(); renderStage(); renderSpec();
  };
  $("#dsInk").oninput = function(){ S.art.ink=this.value; renderStage(); renderSpec(); };
  $("#dsScale").oninput = function(){ S.art.scale=+this.value; $("#dsScaleVal").textContent=this.value+"%"; renderStage(); };
  $("#dsRot").oninput   = function(){ S.art.rot=+this.value;   $("#dsRotVal").textContent=this.value+"\u00b0"; renderStage(); };
  $("#dsArtClear").onclick = function(){
    S.art.kind="none"; S.art.src=null; S.art.name=""; S.art.text="";
    txt.value=""; file.value=""; $("#dsLogoName").textContent="";
    renderAll();
  };
}

/* ========================= mockup attachment =========================
   The factory gets a picture of what the buyer configured, attached to the
   enquiry. The previous studio serialised its SVG stage; this stage is plain
   HTML, so we paint the same thing onto a canvas instead.

   Nothing here may ever fail the send. An enquiry is worth incomparably more
   than its illustration, so every path ends in the callback - including the
   timeout, which exists because a hung image decode would otherwise strand
   the submit with the button disabled.                                     */
function loadImg(src){
  return new Promise(function(res){
    var i = new Image();
    i.onload = function(){ res(i); };
    i.onerror = function(){ res(null); };
    i.src = src;                       /* same-origin or data: - never tainted */
  });
}

function mockupFor(view, cb){
  var done=false, finish=function(v){ if(!done){ done=true; cb(v); } };
  setTimeout(function(){ finish(null); }, 6000);
  try{
    var W=800, H=880;                                   /* 2x the 400x440 space */
    var c=document.createElement("canvas"); c.width=W; c.height=H;
    var x=c.getContext("2d");
    x.fillStyle="#ffffff"; x.fillRect(0,0,W,H);
    loadImg(imgFor(view)).then(function(g){
      if(!g){ finish(null); return; }
      /* object-fit:contain, so the mockup matches what was on screen */
      var s=Math.min(W/g.naturalWidth, H/g.naturalHeight);
      var dw=g.naturalWidth*s, dh=g.naturalHeight*s;
      x.drawImage(g,(W-dw)/2,(H-dh)/2,dw,dh);

      var spots=S.spots.filter(function(sp){ return sideOf(sp.placement)===view; });
      var art = (S.art.kind==="file" && S.art.src) ? loadImg(S.art.src) : Promise.resolve(null);
      art.then(function(logo){
        spots.forEach(function(sp){
          var b=boxFor(sp.placement,view), k=(S.art.scale||100)/100;
          var w=b.w*k*2, h=b.h*k*2;
          var cx=(b.x+b.w/2)*2, cy=(b.y+b.h/2)*2;
          var rot=((S.art.rot||0)+(b.rot||0))*Math.PI/180;
          x.save(); x.translate(cx,cy); if(rot) x.rotate(rot);
          if(logo){
            var r=Math.min(w/logo.naturalWidth, h/logo.naturalHeight);
            x.drawImage(logo, -logo.naturalWidth*r/2, -logo.naturalHeight*r/2,
                        logo.naturalWidth*r, logo.naturalHeight*r);
          } else if(S.art.kind==="text" && S.art.text){
            var longest=S.art.text.split(/\s+/).reduce(function(a,w2){return Math.max(a,w2.length);},1);
            var fs=Math.max(14, Math.min(68, (w*1.65)/Math.max(4,longest)));
            x.font="900 "+fs+'px "Archivo Black","Arial Black",Impact,sans-serif';
            x.fillStyle=S.art.ink; x.textAlign="center"; x.textBaseline="middle";
            x.fillText(S.art.text, 0, 0);
          } else {
            x.strokeStyle="rgba(0,0,0,.35)"; x.setLineDash([8,6]); x.lineWidth=2;
            x.strokeRect(-w/2,-h/2,w,h);
          }
          x.restore();
        });
        var out=null;
        try{ out=c.toDataURL("image/png").split(",")[1]; }catch(e){ out=null; }
        finish(out);
      }, function(){ finish(null); });
    }, function(){ finish(null); });
  }catch(e){ finish(null); }
}

/* Both sides when both carry artwork - the factory needs the back too. */
function mockups(cb){
  var views=["front","back"].filter(function(v){
    return S.spots.some(function(sp){ return sideOf(sp.placement)===v; });
  });
  if(!views.length) views=[S.view];
  var out=[], left=views.length;
  views.forEach(function(v){
    mockupFor(v, function(png){
      if(png) out.push({name:"mockup-"+(S.product.slug||"garment")+"-"+v+".png", data:png});
      if(--left===0) cb(out);
    });
  });
}

/* ========================= the enquiry =========================
   Field names, endpoint and CSRF step are carried over from the previous
   studio unchanged. This form is the page's lead capture; the shape of the
   body is what the CRM expects, so it is copied, not redesigned.          */
function wireForm(){
  var form = document.getElementById("dzForm"); if(!form) return;
  form.addEventListener("submit", function(ev){
    ev.preventDefault();
    var msg = document.getElementById("dzFormMsg"),
        btn = document.getElementById("dzSubmit");
    if(msg){ msg.className="dz-msg"; msg.textContent=""; }
    if(!form.checkValidity()){ form.reportValidity(); return; }

    var fd = new FormData(form);
    var decoration = S.spots.map(function(sp){
      var p=bySlug(D.placements,sp.placement), t=bySlug(D.techniques,sp.technique);
      return (p?p.name:sp.placement)+": "+(t?t.name:sp.technique);
    }).join(" | ") || "not chosen yet";

    var body = {
      form_type:"Design Configurator",
      name: fd.get("name")||"", email: fd.get("email")||"", company: fd.get("company")||"",
      product_type: S.product.name + " / " + decoration,
      quantity: String(totalQty() || fd.get("quantity") || ""),
      message: (fd.get("message")||"") + "\n\n[DESIGN]\n" + specText(),
      source:"design-configurator", source_page:"/design",
      gdpr_consent: fd.get("privacy") ? true : false
    };
    if(S.art.kind==="file" && S.art.src && S.art.name){
      body.files = [{ name:S.art.name, data:String(S.art.src).split(",")[1] }];
    }

    var label = btn ? btn.textContent : "";
    if(btn){ btn.disabled=true; btn.textContent="Sending\u2026"; }
    function restore(){ if(btn){ btn.disabled=false; btn.textContent=label||"Send my design"; } }

    mockups(function(pngs){
      if(pngs && pngs.length){ body.files = (body.files||[]).concat(pngs); }
      fetch("/api/csrf.php",{credentials:"same-origin"})
        .then(function(r){ return r.json(); })
        .then(function(t){
          body.csrf = t.token;
          return fetch("/api/send-email.php",{method:"POST",credentials:"same-origin",
            headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)});
        })
        .then(function(r){ return r.json(); })
        .then(function(j){
          restore();
          if(j && j.success){
            if(msg){ msg.className="dz-msg ok";
              msg.textContent="Thank you \u2014 your design and details are with us. We reply within one working day."; }
            form.reset();
          } else if(msg){
            msg.className="dz-msg err";
            msg.textContent=(j && j.message) || "Something went wrong. Please email info@fabrioza.com.";
          }
        })
        .catch(function(){
          restore();
          if(msg){ msg.className="dz-msg err";
            msg.textContent="We could not send that. Please email info@fabrioza.com and we will pick it up."; }
        });
    });
  });
}

/* The stuck state cannot be detected in CSS, so it is measured: once the
   viewer's own top reaches the nav, sticky has pinned it.

   The first version inserted a 1px sentinel before the viewer and watched it
   with an IntersectionObserver. That silently broke the DESKTOP layout - the
   sentinel became the first GRID ITEM, so it took cell one, the viewer moved
   into column two and the controls wrapped to a new row. Nothing errored and
   the page still looked plausible; the stage was simply 501px wide instead of
   447, which is the width of the other column. Never insert an element into a
   grid just to observe it.

   Reading the viewer's rect adds nothing to the DOM. rAF-throttled on a
   passive listener, so it costs one rect read per frame while scrolling. */
var NAV_H = 65;
function wireSticky(){
  var viewer = $(".ds-viewer"); if(!viewer) return;
  var ticking = false;
  function check(){
    ticking = false;
    viewer.classList.toggle("is-stuck", viewer.getBoundingClientRect().top <= NAV_H + 1);
  }
  addEventListener("scroll", function(){
    if(!ticking){ ticking = true; requestAnimationFrame(check); }
  }, { passive:true });
  addEventListener("resize", check, { passive:true });
  check();
}

/* ========================= wiring ========================= */
function renderAll(){
  reconcile();
  renderGarment(); renderFabric(); renderColour();
  renderPlacements(); renderTrims(); renderServices(); renderSizes();
  renderStage(); renderSpec();
}

function init(){
  if(!document.getElementById("dsStage")) return;   /* not this page */
  reconcile();

  /* Fabric must re-render the SPOTS, not just the spec: the compatibility
     warnings read the fabric, so changing cotton fleece to poly/cotton left
     a stale "will not take sublimation" sitting under a spot where it had
     stopped being true. Colour already did this, because its handler goes
     through renderAll. */
  $("#dsFabric").onchange = function(){
    S.fabric = bySlug(D.fabrics,this.value); renderPlacements(); renderSpec(); };
  $("#dsGsm").onchange    = function(){ S.gsm = parseInt(this.value,10); renderSpec(); };

  $("#dsFlip").onclick = function(){ S.view = (S.view==="back" ? "front" : "back"); renderStage(); };
  $("#dsZoom").onclick = function(){ S.zoom = !S.zoom; renderStage(); };

  /* ------------------------------------------------------------------
     REAL 3D, where we have a model for the garment.

     Only the pullover hoodie has one. Every other garment keeps the photo
     spin, which turns two flat photographs in 3D space - convincing at speed,
     but there is no real side to it.

     The model ships with a NEUTRAL (luminance) texture, not a green one, so a
     single file serves all ten colourways: the colour is applied at runtime as
     baseColorFactor. Baking the colour in would have meant one model per
     colour, ten files for one garment.

     glTF's baseColorFactor is LINEAR, our swatches are sRGB hex, so the
     conversion below is required - passing sRGB straight through renders every
     colour washed out and too light.
     ------------------------------------------------------------------ */
  var MV_SRC = "https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js";
  var mvLoading = null;

  function srgbToLinear(c){
    return c <= 0.04045 ? c/12.92 : Math.pow((c+0.055)/1.055, 2.4);
  }
  function hexToLinear(hex){
    var h = String(hex||"#888888").replace("#","");
    if(h.length === 3) h = h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
    var r = parseInt(h.slice(0,2),16)/255,
        g = parseInt(h.slice(2,4),16)/255,
        b = parseInt(h.slice(4,6),16)/255;
    return [srgbToLinear(r), srgbToLinear(g), srgbToLinear(b), 1];
  }
  /* A device with no WebGL is not an error case to report, it is a device that
     cannot show a 3D model at all - so it gets the photo spin instead, with no
     message and nothing to dismiss. Checked by actually asking for a context:
     model-viewer THROWS inside its own constructor when there is none, which
     never reaches its "error" event, so a handler alone leaves the panel stuck
     on "Loading..." for ever. Measured here, where WebGL is switched off. */
  var _webgl = null;
  function hasWebGL(){
    if(_webgl !== null) return _webgl;
    try{
      var c = document.createElement("canvas");
      _webgl = !!(window.WebGLRenderingContext &&
                  (c.getContext("webgl") || c.getContext("experimental-webgl")));
    }catch(e){ _webgl = false; }
    return _webgl;
  }

  function loadModelViewer(){
    if(window.customElements && customElements.get("model-viewer")) return Promise.resolve();
    if(mvLoading) return mvLoading;
    mvLoading = new Promise(function(res, rej){
      var sc = document.createElement("script");
      sc.type = "module"; sc.src = MV_SRC;
      sc.onload = function(){ res(); };
      sc.onerror = function(){ mvLoading = null; rej(new Error("script")); };
      document.head.appendChild(sc);
    });
    return mvLoading;
  }
  function tint3d(mv){
    try{
      var mats = mv.model && mv.model.materials;
      if(!mats || !mats.length) return;
      var f = hexToLinear(S.colour && S.colour.hex);
      for(var i=0;i<mats.length;i++) mats[i].pbrMetallicRoughness.setBaseColorFactor(f);
    }catch(e){ /* a tint failure must never blank the viewer */ }
  }
  function close3d(){
    var o = $("#ds3d"); if(o){ o.parentNode.removeChild(o); }
    document.removeEventListener("keydown", esc3d);
  }
  function esc3d(e){ if(e.key === "Escape") close3d(); }

  function open3d(src){
    close3d();
    var o = el("div","ds-3d"); o.id = "ds3d";
    var head = el("div","ds-3d-head");
    head.appendChild(el("span","ds-3d-title", S.product.name + " \u00b7 " + (S.colour?S.colour.name:"")));
    var x = el("button","ds-3d-x","Close"); x.type="button"; x.onclick = close3d;
    head.appendChild(x);
    o.appendChild(head);
    var body = el("div","ds-3d-body");
    var msg = el("p","ds-3d-msg","Loading the 3D model\u2026");
    body.appendChild(msg);
    o.appendChild(body);
    o.appendChild(el("p","ds-3d-note",
      "A real 3D model, turned by hand. The photographs above are sharper \u2014 "
      + "this is for looking at the cut and the drape from any angle."));
    $("#dsStage").appendChild(o);
    document.addEventListener("keydown", esc3d);

    loadModelViewer().then(function(){
      var mv = document.createElement("model-viewer");
      mv.setAttribute("src", src);
      mv.setAttribute("alt", S.product.name + " three-dimensional model");
      mv.setAttribute("camera-controls","");
      mv.setAttribute("touch-action","pan-y");
      mv.setAttribute("disable-zoom","");
      mv.setAttribute("auto-rotate","");
      mv.setAttribute("rotation-per-second","26deg");
      mv.setAttribute("environment-image","neutral");
      mv.setAttribute("exposure","1.35");
      mv.setAttribute("shadow-intensity","0.3");
      mv.setAttribute("camera-orbit","-40deg 82deg 105%");
      mv.setAttribute("field-of-view","28deg");
      mv.addEventListener("load", function(){ msg.style.display="none"; tint3d(mv); });
      mv.addEventListener("error", function(){
        clearTimeout(stall);
        msg.textContent = "The 3D model could not load. The photographs above still work.";
      });
      /* Nothing guarantees either event arrives. A viewer stuck on "Loading"
         with no way to tell is worse than an honest failure. */
      var stall = setTimeout(function(){
        if(msg.style.display !== "none"){
          msg.textContent = "The 3D model is taking too long. Close this and use the photographs.";
        }
      }, 15000);
      mv.addEventListener("load", function(){ clearTimeout(stall); });
      body.appendChild(mv);
    }, function(){
      msg.textContent = "The 3D viewer could not load. The photographs above still work.";
    });
  }

  $("#dsSpin").onclick = function(){
    var model = MODELS[S.product.slug];
    if(model && hasWebGL()){ open3d(model); return; }
    var st = $("#dsStage");
    st.classList.remove("is-spin"); void st.offsetWidth;   /* restart the animation */
    st.classList.add("is-spin");
    /* Swap the photograph at the half-turn, so the garment really does come
       round to its other side instead of spinning the same picture. */
    clearTimeout(init._half); clearTimeout(init._end);
    init._half = setTimeout(function(){ S.view = (S.view==="back"?"front":"back"); renderStage(); }, 760);
    init._end  = setTimeout(function(){ st.classList.remove("is-spin"); }, 1700);
  };

  $("#dsCopy").onclick = doCopy;
  $("#dsWa").onclick   = doWhatsApp;
  $("#dsPrice").onclick= doGetPrice;

  wireArt();
  wireForm();
  wireSticky();
  renderAll();
}

if(document.readyState==="loading") document.addEventListener("DOMContentLoaded", init);
else init();
})();
