export function theme(root=document.documentElement){
 const media=matchMedia("(prefers-color-scheme: dark)");
 let mode="system";
 try{mode=localStorage.getItem("ui-mode")||mode}catch{}
 function apply(){
  const dark=mode==="dark"||(mode!=="light"&&media.matches);
  root.classList.remove("dark");
  root.dataset.theme=dark?"dark":"light"
 }
 apply();media.addEventListener("change",apply);
 return {select(next:"system"|"light"|"dark"){
  mode=next;apply();try{localStorage.setItem("ui-mode",next)}catch{}
 },dispose(){media.removeEventListener("change",apply)}}
}
