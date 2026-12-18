"use client";
import {Component,createContext,lazy,Suspense,useContext,useEffect,useId,useState,type ReactNode} from "react";
type Entry = {id:string,title:string};
type Reader = (id:string,signal:AbortSignal)=>Promise<Entry>;
const ReaderContext=createContext<Reader|null>(null);
const Details=lazy(()=>import("./detail"));
class Boundary extends Component<{children:ReactNode},{failed:boolean}>{
  state={failed:false};
  static getDerivedStateFromError(){return {failed:true}}
  render(){return this.state.failed?<p role="alert">View unavailable. <a href="">Reload this page</a></p>:this.props.children}
}
function useEntry(id:string){
  const read=useContext(ReaderContext);
  if(!read)throw Error("Missing scoped reader");
  const [retry,setRetry]=useState(0);
  const [state,set]=useState<{tag:"pending"|"error"}|{tag:"ready",value:Entry}>({tag:"pending"});
  useEffect(()=>{
    const c=new AbortController();
    set({tag:"pending"});
    Promise.resolve().then(()=>read(id,c.signal)).then(value=>{
      if(value.id!==id)throw Error("Mismatched entry");
      if(!c.signal.aborted)set({tag:"ready",value});
    }).catch(()=>{if(!c.signal.aborted)set({tag:"error"})});
    return ()=>c.abort()
  },[id,read,retry]);
  return {state,reload:()=>setRetry(x=>x+1)}
}
function RecordView({id}:{id:string}){
  const {state,reload}=useEntry(id);
  if(state.tag==="pending")return <p role="status">Loading record…</p>;
  if(state.tag!=="ready")return <button onClick={reload}>Read failed. Try again</button>;
  return <Suspense fallback={<p role="status">Opening details…</p>}><Details title={state.value.title}/></Suspense>
}
// Supply a stable reader from a client adapter. Server components pass serializable IDs only.
export function Route({scope,id,read}:{scope:string,id:string,read:Reader}){
  return <Boundary key={JSON.stringify([scope,id])}><ReaderContext.Provider value={read}><RecordView id={id}/></ReaderContext.Provider></Boundary>
}
export function Search({onApply}:{onApply:(query:string)=>void}){
  const [q,set]=useState("");const id=useId();
  return <form role="search" onSubmit={e=>{e.preventDefault();onApply(q.trim())}}>
    <label htmlFor={id}>Find records</label><input id={id} type="search" value={q} onChange={e=>set(e.target.value)}/>
    <button>Apply</button></form>
}
