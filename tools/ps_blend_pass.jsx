// The Living Past — Photoshop blending pass 3 (2026-09-23), run against LivingPast_VolV_layers.psd.
// Eric: "start really placing the animals and blending them in with photoshop." The layered PSD hands
// over UNTINTED cutouts; this pass seats each one in its light by eye-tuned adjustments, per group:
//   sea   -> cool cyan-blue colour balance + lowered brightness, darker the deeper it hangs; depth softens
//   land  -> the low sunset key: warm mids, cooler shadows, a touch of haze (flatter contrast) with distance
//   window animals (shore / burrow / log) -> lit by the window's own light, so only a light warm match + soften
// Every organism layer is left as a real, editable layer; nothing is merged or rasterised further.
// always start from the untouched layered export so a re-run never stacks adjustments on adjustments
while (app.documents.length) app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);
var doc = app.open(new File("/Users/ericeldridge/dino_art/living_past/plates/LivingPast_VolV_layers.psd"));
function find(id){ for (var i = 0; i < doc.artLayers.length; i++) if (doc.artLayers[i].name.indexOf(id + " ") === 0 && doc.artLayers[i].name.indexOf(" · ") > 0) return doc.artLayers[i]; return null; }
function pick(l){ doc.activeLayer = l; return l; }
var log = [];
// bright = brightness delta, con = contrast delta, cb = [shadows],[mids],[highs] (R/G/B-ish), blur = px
var P = {
  // ---- sea: (bright, con, shadows, mids, highs, blur)
  CR25:[-14,-6,[-9,0,6],[-12,0,9],[-5,0,4],0.5],   // Mosasaurus, mid depth
  CR26:[-30,-10,[-11,1,9],[-15,0,12],[-7,0,5],0.7], // Prognathodon, abyss
  CR29:[-30,-10,[-11,1,9],[-15,0,12],[-7,0,5],0.6], // Crow shark
  CR27:[-8,-4,[-7,0,5],[-10,0,7],[-4,0,3],0.4],     // Xiphactinus, sunlit water
  CR28:[-8,-4,[-7,0,5],[-10,0,7],[-4,0,3],0.4],
  CR24:[-10,-4,[-7,0,5],[-10,0,7],[-4,0,3],0.3],
  CR30:[-10,-4,[-7,0,5],[-10,0,7],[-4,0,3],0.3],
  CR31:[-88,-30,[-20,4,16],[-24,4,18],[-12,2,8],0.8], // Inoceramus on the floor: was a pale coin
  CR32:[-80,-30,[-20,4,16],[-24,4,18],[-12,2,8],0.6],
  // ---- land: warm key, haze by distance
  CR01:[0,0,[-4,0,4],[5,1,-4],[6,3,-5],0],            // rex — nearest, keeps full contrast
  CR05:[0,0,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR22:[0,4,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR02:[0,4,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR03:[0,4,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR04:[0,4,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR07:[-2,-8,[0,0,2],[5,1,-4],[6,3,-5],0.4],
  CR08:[-2,-8,[0,0,2],[5,1,-4],[6,3,-5],0.4],
  CR17:[0,4,[-4,0,4],[5,1,-4],[6,3,-5],0],
  CR06:[-4,-10,[-3,0,4],[4,1,-3],[5,2,-4],0.4],        // pterosaur against sunset sky
  // ---- windows: their own light
  CR18:[0,0,[0,0,0],[6,2,-4],[8,3,-6],0.3],  CR19:[0,0,[0,0,0],[6,2,-4],[8,3,-6],0.3],
  CR20:[0,0,[0,0,0],[6,2,-4],[8,3,-6],0.3],  CR21:[0,0,[0,0,0],[6,2,-4],[8,3,-6],0.3],
  CR23:[0,0,[0,0,0],[6,2,-4],[8,3,-6],0.3],
  CR09:[-4,0,[0,0,0],[10,3,-8],[12,4,-10],0.3], CR10:[-4,0,[0,0,0],[10,3,-8],[12,4,-10],0.3],
  CR15:[-6,-4,[0,0,0],[10,3,-8],[12,4,-10],0.3],
  CR11:[0,0,[0,0,0],[4,1,-3],[6,2,-4],0], CR12:[0,0,[0,0,0],[4,1,-3],[6,2,-4],0],
  CR13:[0,0,[0,0,0],[4,1,-3],[6,2,-4],0], CR14:[0,0,[0,0,0],[4,1,-3],[6,2,-4],0],
  CR16:[0,0,[0,0,0],[0,0,0],[0,0,0],0]
};
var LAND = {CR01:1,CR02:1,CR03:1,CR04:1,CR05:1,CR07:1,CR08:1,CR22:1};
for (var id in P) {
  var l = find(id); if (!l) { log.push("MISSING " + id); continue; }
  pick(l); var q = P[id];
  try {
    if (q[0] || q[1]) l.adjustBrightnessContrast(q[0], q[1]);
    l.adjustColorBalance(q[2], q[3], q[4], true);
    if (q[5] > 0) l.applyGaussianBlur(q[5]);
    if (LAND[id]) l.applyUnSharpMask(70, 1.1, 2);   // the rex's crispness, for the whole land group
    log.push("ok " + id);
  } catch (e) { log.push("ERR " + id + " " + e); }
}
// hyphae are translucent: screen them onto the roots instead of pasting a cutout
var f = find("CR16"); if (f) { f.blendMode = BlendMode.SCREEN; f.opacity = 85; }
var out = new File("/Users/ericeldridge/dino_art/living_past/plates/LivingPast_VolV_blend_v3.psd");
doc.saveAs(out, new PhotoshopSaveOptions(), true);
var png = new File("/Users/ericeldridge/dino_art/living_past/plates/_blend_v3_flat.png");
// flatten a duplicate for the preview, never the working doc
var dup = doc.duplicate("preview");
for (var i = dup.artLayers.length - 1; i >= 0; i--) if (dup.artLayers[i].name.indexOf("REFERENCE") === 0) dup.artLayers[i].visible = false;
dup.flatten(); dup.saveAs(png, new PNGSaveOptions(), true); dup.close(SaveOptions.DONOTSAVECHANGES);
log.join("\n");
