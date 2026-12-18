export function transition(state,event){
 if(event.type==="begin"&&["idle","declined"].includes(state.tag)&&event.id)
   return {tag:"pending",id:event.id}
 if(!state.id||event.id!==state.id||!["pending","uncertain"].includes(state.tag))return state
 if(event.type==="timeout")return {...state,tag:"uncertain"}
 if(event.type==="confirmed"&&event.receipt)return {...state,tag:"paid",receipt:event.receipt}
 if(event.type==="rejected")return {...state,tag:"declined"}
 return state
}
