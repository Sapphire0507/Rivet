// Call around a synchronous DOM reorder. Use an untransformed wrapper per item.
const active=new WeakMap<HTMLElement,Animation>();
export function reorder(nodes:HTMLElement[],commit:()=>void){
 const old=nodes.map(n=>n.getBoundingClientRect());
 nodes.forEach(n=>active.get(n)?.cancel());
 commit();
 if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;
 const next=nodes.map(n=>n.getBoundingClientRect());
 nodes.forEach((n,i)=>{
  if(!n.isConnected||!n.animate)return;
  const dx=old[i].left-next[i].left,dy=old[i].top-next[i].top;
  if(!(dx||dy))return;
  const animation=n.animate([{transform:'translate('+dx+'px,'+dy+'px)'},{transform:'none'}],
   {duration:200,easing:"cubic-bezier(.2,.7,.2,1)",delay:Math.min(i,4)*20});
  active.set(n,animation)
 })
}
export function swipe(node:HTMLElement,step:(direction:-1|1)=>void){
 // Provide previous and next buttons that call the same step function.
 const c=new AbortController(),opts={signal:c.signal};
 let start:{id:number,x:number,y:number}|undefined;
 node.addEventListener("pointerdown",e=>{
  if(e.isPrimary&&e.button===0){node.setPointerCapture(e.pointerId);start={id:e.pointerId,x:e.clientX,y:e.clientY}}
 },opts);
 node.addEventListener("pointerup",e=>{
  if(start?.id!==e.pointerId)return;
  const x=e.clientX-start.x,y=e.clientY-start.y;start=undefined;
  if(Math.abs(x)>48&&Math.abs(x)>2*Math.abs(y))step(x<0?1:-1)
 },opts);
 node.addEventListener("lostpointercapture",()=>{start=undefined},opts);
 return ()=>c.abort()
}
