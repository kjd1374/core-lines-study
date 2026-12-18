// MIT · Baljugalpi. Run from the study root with Node and GitHub CLI.
// First successful response per source. Re-running later observes a new index.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync,appendFileSync,mkdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import assert from 'node:assert/strict'
const p=JSON.parse(readFileSync('plan.json'))
const [out,cache]=process.argv.slice(2)
if(!out||!cache)throw Error('Usage: node scripts/discover.mjs NEW_LOG_DIRECTORY NEW_PRIVATE_CACHE')
for(const d of [out,cache])mkdirSync(d,{recursive:true})
const hash=x=>createHash('sha256').update(x).digest('hex')
const now=()=>new Date().toISOString()
const keys=['A','B','C','D']
const save=(path,val)=>writeFileSync(path,JSON.stringify(val,null,2)+'\n',{flag:'wx'})
for(const k of keys){
 const file=join(out,k+'.json'),dest=join(cache,'raw-'+k)
 if(existsSync(file))continue
 const url=new URL(k==='D'?p.D.url:p.github.url)
 if(k!=='D')for(const [key,v] of Object.entries({q:p.github.queries[k],sort:p.github.sort,order:p.github.order,page:p.github.page,per_page:p.github.per_page}))url.searchParams.set(key,v)
 const began=now()
 let raw
 try{
  if(k==='D'){
   const res=await fetch(url,{redirect:'error',signal:AbortSignal.timeout(45000)})
   assert.equal(res.status,200)
   raw=Buffer.from(await res.arrayBuffer())
  }else{
   raw=execFileSync('gh',['api','--method','GET',url.href],{maxBuffer:12*1024*1024,timeout:45000})
  }
 }catch(e){
  appendFileSync(join(out,'failures.jsonl'),JSON.stringify({key:k,url:url.href,began,ended:now(),error:e.name,status:e.status??e.cause?.code??null})+'\n')
  throw e
 }
 const ended=now()
 writeFileSync(dest,raw,{flag:'wx',mode:0o600})
 const data=JSON.parse(raw),snapshot={key:k,url:url.href,began,ended,bytes:raw.length,rawSHA256:hash(raw)}
 if(k==='D'){
  const eligible=data.filter(x=>x.is_active===true&&x.type==='coin'&&Number.isInteger(x.rank)&&x.rank>0)
  snapshot.rowsReturned=data.length
  snapshot.positiveActiveCoins=eligible.length
  snapshot.hits=eligible.sort((x,y)=>x.rank-y.rank).slice(0,p.D.take).map(({id,name,symbol,rank,type,is_active},i)=>({slot:k+(i+1),id,name,symbol,rank,type,is_active}))
 }else{
  snapshot.totalCount=data.total_count
  snapshot.incomplete=data.incomplete_results
  snapshot.hits=data.items.slice(0,p.github.per_page).map(({id,full_name,html_url,stargazers_count,archived,private:isPrivate,fork,created_at,pushed_at,default_branch},i)=>({slot:k+(i+1),id,full_name,html_url,stargazers_count,archived,isPrivate,fork,created_at,pushed_at,default_branch}))
 }
 save(file,snapshot)
 console.log(k,ended,snapshot.totalCount??snapshot.positiveActiveCoins,snapshot.incomplete??'',snapshot.hits.map(x=>x.full_name??x.id).join(', '))
}
const rows=keys.flatMap(k=>JSON.parse(readFileSync(join(out,k+'.json'))).hits)
const order=p.order.map(slot=>rows.find(x=>x.slot===slot)??{slot,missing:true})
save(join(out,'order.json'),order)
