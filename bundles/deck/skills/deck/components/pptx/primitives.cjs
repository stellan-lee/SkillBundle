/** Optional PptxGenJS primitives. Copy into a job; do not mutate the installed skill.
 * All text/chart objects are native. Fonts remain local. No customer brand is assumed.
 */
const DEFAULT_THEME = Object.freeze({
  ink: '132D50', accent: '2257BD', secondary: '008C95', muted: '67768A',
  line: 'DCE4EC', soft: 'F3F6FA', paper: 'FFFFFF',
  fontFace: 'Aptos', titlePt: 28, bodyPt: 18, captionPt: 10,
  width: 13.333333, height: 7.5,
});
function checkBox(box, theme = DEFAULT_THEME) {
  for (const k of ['x','y','w','h']) if (!Number.isFinite(box[k])) throw new Error(`Invalid box ${k}`);
  if (box.w <= 0 || box.h <= 0 || box.x < 0 || box.y < 0 || box.x + box.w > theme.width + .001 || box.y + box.h > theme.height + .001) throw new Error('Object is outside canvas');
}
function text(slide, value, box, opts = {}, theme = DEFAULT_THEME) {
  checkBox(box, theme);
  slide.addText(String(value), { ...box, fontFace: theme.fontFace, fontSize: theme.bodyPt,
    color: theme.ink, margin: 0, breakLine: false, valign: 'mid', ...opts });
}
function base(pptx, {id, title, subtitle='', page='', disclosure='', theme=DEFAULT_THEME}) {
  const slide = pptx.addSlide(); slide.background = { color: theme.paper };
  slide.addShape(pptx.ShapeType.rect, { x:.42, y:.46, w:.055, h:.46, line:{color:theme.accent}, fill:{color:theme.accent} });
  text(slide,title,{x:.64,y:.38,w:12.1,h:.62},{fontSize:theme.titlePt,bold:true},theme);
  if (subtitle) text(slide,subtitle,{x:.64,y:1.05,w:12.05,h:.45},{fontSize:15,color:theme.muted},theme);
  slide.addShape(pptx.ShapeType.line, {x:.64,y:6.97,w:12.02,h:0,line:{color:theme.line,width:1}});
  if (disclosure) text(slide,disclosure,{x:.64,y:7.04,w:11.6,h:.23},{fontSize:theme.captionPt,color:theme.muted},theme);
  text(slide,page,{x:12.27,y:7.04,w:.38,h:.23},{fontSize:theme.captionPt,color:theme.muted,align:'right'},theme);
  slide.addNotes(`deck.slide.id=${id}\nScope, source locators and validation notes belong here; no internal secrets.`);
  return slide;
}
function metric(slide, {label,value,box,theme=DEFAULT_THEME}) {
  checkBox(box,theme);
  text(slide,label,{x:box.x,y:box.y,w:box.w,h:.34},{fontSize:14,color:theme.muted},theme);
  text(slide,value,{x:box.x,y:box.y+.4,w:box.w,h:.72},{fontSize:32,bold:true,color:theme.accent},theme);
}
function imageContain(slide, {path, pixelWidth,pixelHeight, box,theme=DEFAULT_THEME}) {
  checkBox(box,theme);
  if (!(pixelWidth>0 && pixelHeight>0)) throw new Error('Image dimensions must be supplied, not guessed');
  const scale=Math.min(box.w/pixelWidth,box.h/pixelHeight),w=pixelWidth*scale,h=pixelHeight*scale;
  slide.addImage({path,x:box.x+(box.w-w)/2,y:box.y+(box.h-h)/2,w,h});
}
function lineChart(pptx,slide,{labels,series,box,yTitle,xTitle,theme=DEFAULT_THEME}) {
  checkBox(box,theme);
  if (!labels.length || series.some(s=>s.values.length!==labels.length || s.values.some(v=>!Number.isFinite(v)))) throw new Error('Chart labels/values do not align or contain non-finite numbers');
  slide.addChart(pptx.ChartType.line,series.map(s=>({name:s.name,labels,values:s.values})),{
    ...box,catAxisTitle:xTitle,valAxisTitle:yTitle,showCatAxisTitle:true,showValAxisTitle:true,catAxisTitleFontFace:theme.fontFace,valAxisTitleFontFace:theme.fontFace,catAxisTitleFontSize:12,valAxisTitleFontSize:12,showTitle:false,
    showLegend:true,legendPos:'b',legendFontSize:12,catAxisLabelFontSize:11,valAxisLabelFontSize:11,
    chartColors:series.map((s,i)=>s.color || [theme.accent,theme.secondary,theme.muted][i%3]),
    showMarker:false,lineSize:2.5,showValue:false,showCatName:false,
    valGridLine:{color:theme.line,width:1},catAxisLineColor:theme.muted,valAxisLineColor:theme.muted,
    fontFace:theme.fontFace,showBorder:false,
  });
}
module.exports={DEFAULT_THEME,checkBox,text,base,metric,imageContain,lineChart};
