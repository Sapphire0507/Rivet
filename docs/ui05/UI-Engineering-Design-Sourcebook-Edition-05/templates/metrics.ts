// Report local diagnostics only. Never log text, URLs or account identifiers.
export function observe(report:(type:string,start:number,duration:number)=>void){
 if(typeof PerformanceObserver==="undefined")return ()=>{};
 const observers:PerformanceObserver[]=[];
 for(const type of ["largest-contentful-paint","longtask","layout-shift"]){
  if(!PerformanceObserver.supportedEntryTypes.includes(type))continue;
  const o=new PerformanceObserver(list=>list.getEntries().forEach(e=>report(e.entryType,e.startTime,e.duration)));
  o.observe({type,buffered:true});observers.push(o)
 }
 return ()=>observers.forEach(o=>o.disconnect())
}
