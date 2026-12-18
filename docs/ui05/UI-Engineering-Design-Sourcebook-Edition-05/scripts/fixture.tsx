import {createRoot} from 'react-dom/client'
import {useState} from 'react'
import {CompositionComparison,WorkspaceShell,ExpandableDetails} from '../templates/react-patterns'
import {Search,Route} from '../templates/route'
import {theme} from '../templates/theme'
const preferences=theme()
let first=true
async function read(id:string,signal:AbortSignal){
 if(id==='fail'&&first){first=false;throw Error('Fixture rejection')}
 signal.throwIfAborted()
 return {id,title:'Survey '+id}
}
function App(){
 const [id,set]=useState('18')
 return <WorkspaceShell title="Survey room" navigation={<a href="#workspace-main">Records</a>} inspector="Western ranges">
 <CompositionComparison/>
 <ExpandableDetails label="Weather">Low cloud</ExpandableDetails>
 <Search onApply={set}/>
 <Route scope="demo" id={id} read={read}/>
 <button onClick={()=>preferences.select("dark")}>Dark theme</button>
 </WorkspaceShell>
}
createRoot(document.getElementById('app')!).render(<App/>)
