function solve(v){
 if(v.length!==4||v.some(x=>!Number.isInteger(x)||Math.abs(x)>99))throw Error('收益须为 −99 到 99 之间的整数');
 const floors=[Math.min(v[0],v[1]),Math.min(v[2],v[3])];
 const value=Math.max(...floors);
 const choices=['push','hold'].filter((_,i)=>floors[i]===value);
 const edges=['push','hold'].map((id,i)=>({id,evidence:'example menu',next:{kind:'reply',edges:['pass','respond'].map((id,j)=>({id,evidence:'illustrative utility',stop:'horizon',utility:{'u:points':v[i*2+j]}}))}}));
 return {floors,value,choices,request:{abi:'RFDS.P08.1',seat:'A',observation:'Two sites',complete:true,depth:2,goal:'maximin',axes:['u:points'],worlds:[{id:'one',tree:{kind:'own',edges}}]}};
}
if(typeof module!=='undefined')module.exports=solve;
else{
 const all=s=>[...document.querySelectorAll(s)],el=id=>document.getElementById(id);
 const fields=all('input'),presets=[[3,0,1,1],[3,2,1,1],[3,1,2,1],[4,-2,0,-1]];
 function render(){
 const v=fields.map(x=>x.valueAsNumber);
 all('nav button').forEach((b,i)=>b.setAttribute('aria-pressed',presets[i].every((x,k)=>x===v[k])));
 try{
 const {floors,value,choices,request}=solve(v);
 all('article').forEach((a,i)=>{a.classList.toggle('win',floors[i]===value);a.querySelector('output').textContent='保底 '+floors[i]});
 fields.forEach((x,i)=>x.parentNode.classList.toggle('worst',v[i]===floors[i>>1]));
 const tie=choices.length===2,attack=choices[0]==='push';
 el('best').textContent=(tie?'两路并列':attack?'推荐进攻':'推荐留守')+'　'+value;
 el('why').textContent='进攻最差为 '+floors[0]+'，留守最差为 '+floors[1]+'。'+(tie?'当前目标无法区分两种选择。':'选择'+(attack?'进攻':'留守')+'可把最差结果提高 '+Math.abs(floors[0]-floors[1])+'。');
 el('download').disabled=false;el('download').onclick=()=>{
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(request,null,2)],{type:'application/json'}));a.download='decision.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
 }catch(e){el('download').disabled=true;el('best').textContent=e.message;el('why').textContent='';all('output').forEach(x=>x.textContent='—');all('.win,.worst').forEach(x=>x.classList.remove('win','worst'))}
 }
 fields.forEach(x=>{x.min=-99;x.max=99;x.oninput=render});
 all('nav button').forEach((b,i)=>b.onclick=()=>{fields.forEach((x,j)=>x.value=presets[i][j]);render()});render();
}
