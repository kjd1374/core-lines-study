// MIT · Baljugalpi. Run in the repository root. No network by default.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const read=p=>JSON.parse(readFileSync(p+'.json'))
const p=read('plan'),s=read('selection'),a=read('discovery/order')
const snap=['A','B','C','D'].map(k=>read('discovery/'+k))
const hits=snap.flatMap(x=>x.hits),sha=/^[0-9a-f]{40}$/,hash=/^[0-9a-f]{64}$/
assert.equal(s.cutoff,p.cutoff)
assert.equal(read('start').cutoffUTC,new Date(p.cutoff).toISOString())
let prev=Date.parse(p.cutoff)
for(const q of snap){
 assert(Date.parse(q.began)>=prev&&Date.parse(q.ended)>=Date.parse(q.began))
 prev=Date.parse(q.ended)
 assert.match(q.rawSHA256,hash)
 const u=new URL(q.url),gh=p.github
 if(q.key==='D'){
  assert.equal(q.url,p.D.url)
  const list=read('discovery/D-ranked-input')
  assert.equal(list.length,q.positiveActiveCoins)
  assert(list.every(([id,r])=>id&&Number.isInteger(r)&&r>0))
  const top=list.sort((a,b)=>a[1]-b[1]).slice(0,p.D.take)
  assert.deepEqual(q.hits.map(r=>[r.id,r.rank]),top)
  for(const x of q.hits){
   assert(x.type==='coin'&&x.is_active)
   assert.equal(s.directories[x.slot].id,x.id)
  }
 }else{
  assert.equal(u.origin+u.pathname,gh.url)
  assert.deepEqual(Object.fromEntries(u.searchParams),{q:gh.queries[q.key],sort:gh.sort,order:gh.order,page:String(gh.page),per_page:String(gh.per_page)})
  assert.equal(q.incomplete,false)
  assert.equal(q.hits.length,gh.per_page)
  for(const [i,x] of q.hits.entries()){
   assert(!x.archived&&!x.isPrivate)
   if(i)assert(q.hits[i-1].stargazers_count>=x.stargazers_count)
   const t=s.readmeChecks[x.slot]
   assert.equal(s.sources[t.id].canonical,x.full_name)
   assert.match(t.readmeSHA256,hash)
   assert.deepEqual(t.termsFound,[...gh.queries[q.key].matchAll(/"([^"]+)"/g)].map(m=>m[1]))
  }
 }
 assert(q.hits.every((x,i)=>x.slot===q.key+(i+1)))
}
assert.deepEqual(a,p.order.map(k=>hits.find(x=>x.slot===k)))
assert.equal(new Set(a.map(x=>x.slot)).size,hits.length)
assert.deepEqual(s.log.map(x=>x.slot),p.order)
for(const [k,m] of Object.entries(s.sources)){
 assert.match(m.sha,sha)
 assert.equal(m.branch,m.defaultBranch)
 assert.equal(m.sha,m.observedTip)
 assert(Date.parse(m.committerUTC)<=Date.parse(p.cutoff))
 assert.equal(m.tipUTC,m.committerUTC)
 const q=new URL(m.historyQuery)
 assert.equal(q.searchParams.get('sha'),m.branch)
 assert.equal(q.searchParams.get('until'),p.cutoff)
 assert.equal(m.url,'https://github.com/'+m.canonical+'/commit/'+m.sha)
}
const seen=new Set(),chosen=[],pool=[],docs=new Map()
function document(id,path,sha256,terms=[]){
 const m=s.sources[id]
 const url='https://raw.githubusercontent.com/'+m.canonical+'/'+m.sha+'/'+path.split('/').map(encodeURIComponent).join('/')
 assert.match(sha256,hash)
 const prev=docs.get(url)
 if(prev)assert.equal(prev.sha256,sha256)
 docs.set(url,{sha256,terms:[...new Set([...(prev?.terms||[]),...terms])]})
}
for(const t of Object.values(s.readmeChecks))document(t.id,t.readme,t.readmeSHA256,t.termsFound)
for(const t of [s.baseline,...s.log]){
 assert(t.why&&t.paths.length)
 for(const ref of t.paths){
  assert(ref.url.startsWith('https://'))
  if(!ref.id)continue
  assert(ref.from>=1&&ref.to>=ref.from)
  assert(ref.url.includes('/blob/'+s.sources[ref.id].sha+'/'))
  document(ref.id,ref.path,ref.sha256)
 }
 if(t.slot==='AT'||t.eligible){
  assert(t.network&&t.node&&t.license&&t.implementation.length)
  for(const id of t.implementation){
   assert(!s.sources[id].archived)
   assert(t.maint.some(m=>m.id===id))
  }
  for(const m of t.maint){
   assert(t.implementation.includes(m.id))
   assert(Date.parse(m.date)>=Date.parse(p.maintenance_since)&&Date.parse(m.date)<=Date.parse(p.cutoff))
   assert(m.reason&&m.url.startsWith('https://github.com/'+s.sources[m.id].canonical+'/'))
  }
 }
 if(t.slot==='AT')continue
 assert.equal(t.index,seen.size+1)
 if(t.duplicateOf)assert(seen.has(t.duplicateOf)&&!t.eligible)
 if(t.eligible){
  assert(!pool.includes(t.network)&&t.network!==s.baseline.network)
  pool.push(t.network)
  const select=pool.length<=p.maximum
  assert.equal(t.action,select?'select':'reserve')
  if(select)chosen.push(t.slot)
 }else assert.equal(t.action,t.duplicateOf?'duplicate':'exclude')
 seen.add(t.slot)
}
assert(!s.d7Tree.truncated)
if(process.argv.includes('--documents')){
 for(const [url,d] of docs){
  const resp=await fetch(url,{signal:AbortSignal.timeout(45000)})
  assert.equal(resp.status,200,url)
  const buf=Buffer.from(await resp.arrayBuffer())
  assert.equal(createHash('sha256').update(buf).digest('hex'),d.sha256,url)
  const text=buf.toString('utf8').toLowerCase().replace(/\s+/g,' ')
  for(const t of d.terms)assert(text.includes(t),url+' '+t)
 }
 console.log('Read and verified pinned source documents:',docs.size)
}
const code=x=>'`'+x+'`'
const link=(label,url)=>'['+label+']('+url+')'
const L=[]
const add=(...s)=>L.push(...s)
const refs=t=>t.paths.map(r=>link(r.label,r.url)).join(' · ')
const pin=id=>{
 const m=s.sources[id]
 return link(m.canonical+'@'+m.sha.slice(0,12),m.url)
}
const detail=t=>{
 const ids=t.implementation
 add('### '+t.slot+' · '+t.network+' · '+t.node,'',t.why,'',refs(t),'')
 for(const id of ids){
  const m=s.sources[id]
  add('- '+link(m.canonical,m.url)+' · '+code(m.branch)+' · '+code(m.sha)+' · '+m.committerUTC)
 }
 for(const x of t.maint)add('- '+link((x.kind==='runtime'?x.ref.slice(0,12):x.ref),x.url)+' · '+x.date+' · '+x.reason)
 add('','License evidence — '+t.license+'.'.repeat(Number(!t.license.endsWith('.'))),'')
}
const base='https://github.com/kjd1374/core-lines-study/blob/'+s.planCommit
add('# Selection frozen before measurement','',link('Original plan',base+'/PLAN.md')+' · [Exact decisions, pins, dates, document hashes and directory links](selection.json) · [Interleaved hits](discovery/order.json)','',
'On 18 December 2026 I froze eligibility at 03:00 UTC and published the plan before discovery. This log fixes '+chosen.map(k=>k+' '+s.log.find(x=>x.slot===k).network).join(', ')+' for measurement against Atto. No implementation line counts were used or produced at this stage. The same maintenance window applies throughout, from '+p.maintenance_since+' to '+p.cutoff+' inclusive.','',
'## Discovery','',
'| Source | Request began (UTC) | Returned (UTC) | Index matches¹ | Retained |',
'| --- | --- | --- | ---: | ---: |')
for(const t of snap)add('| '+link(t.key,'discovery/'+t.key+'.json')+' | '+t.began+' | '+t.ended+' | '+(t.totalCount??t.positiveActiveCoins)+' | '+t.hits.length+' |')
add('','¹ GitHub search totals, or active positive-ranked coins in the directory. All three GitHub responses were complete at the requested depth. All 24 search positions contain the literal phrases when lowercasing the pinned README text and collapsing whitespace. No alternate queries, replacements or failed discovery requests. Directory input order among [qualifying IDs and ranks](discovery/D-ranked-input.json) is preserved. The JSON records contain response fingerprints and the selected fields, not full API dumps. The live indexes can change.','',
'The three README searches targeted small implementations. They also found educational material and resource lists. Sorting by stars and adding a high-rank directory favors prominent projects. Neither the terms nor prominence imply small size. A directory asset is a lead only. I checked network identity separately. A catalogue never promotes the projects it lists into the sample.','',
'## All '+s.log.length+' positions','',
'There were '+pool.length+' distinct eligible networks. The first '+chosen.length+' qualify for measurement and the remaining '+(pool.length-chosen.length)+' are reserves. Duplicates retain their original positions. The table stays in the exact frozen order. Details below include the maintenance and build/run evidence for every eligible implementation.','',
'| # | Slot | Matched project or directory entry | Decision | Reason and evidence |',
'| ---: | --- | --- | --- | --- |')
for(const t of s.log){
 const x=a[t.index-1],name=x.full_name?link(x.full_name,s.sources[s.readmeChecks[t.slot].id].url)+' ('+x.stargazers_count+' stars)':link(x.name,s.directories[t.slot].url)+' (rank '+x.rank+')'
 const desc=t.eligible?t.network+' · '+t.implementation.map(pin).join(' + '):t.why+' '+refs(t)
 add('| '+t.index+' | '+t.slot+' | '+name+' | **'+t.action+'** | '+desc+' |')
}
add('','## How to read the evidence','',
'For every project, I recorded the canonical default branch tip, then queried its commits through the cutoff. The first returned commit matched the observed tip in every case. Dates beside source pins are committer dates in UTC. The JSON also records author dates and retrieval times. Branch names such as staging, master and develop are intentional. A production implementation can have an unreleased tip. Release dates below establish maintenance of the implementation and are distinct from source pins. No assumption that a tagged binary is identical to the chosen snapshot.','',
'Open-source evidence uses repository license metadata, project terms and source availability. GitHub’s summary can miss combined or custom licenses. Status as a live standalone network rests on project documentation, actual node roles, mainnet instructions and release or runtime evidence. This is a static screen. I did not execute nodes, test liveness, validate release binaries or audit upstream licenses. Pinned source documents are primary evidence. External guide links are supporting, mutable references.','',
'## Fixed comparator','')
detail(s.baseline)
for(const action of ['select','reserve']){
 add('## '+(action==='select'?'Selected in order':'Eligible reserves, outside the measured set'),'')
 for(const t of s.log.filter(t=>t.action===action))detail(t)
}
add('## Recheck this log','',
'Using Node.js 26.10.0, run `node scripts/selection.mjs` from the repository root. This offline check reconstructs order and decisions from the stored evidence, checks dates and pins and compares this page with its rendering. Add `--documents` to fetch all '+docs.size+' cited source documents, compare hashes and check the search terms. Human eligibility judgments remain open to review.','',
'For a new live observation with GitHub CLI 2.102.0 configured for API access, use `node scripts/discover.mjs NEW_LOG_DIRECTORY NEW_PRIVATE_CACHE` with empty destinations. The original arguments were `discovery ../cache`. Rerunning later cannot reconstruct past search indexes. No credentials are required to read the published log.','')
const md=L.join('\n')
if(process.argv.includes('--render'))writeFileSync('SELECTION.md',md)
else assert.equal(readFileSync('SELECTION.md','utf8'),md)
console.log(a.length,'positions,',pool.length,'eligible, selected',chosen.join(', '),Object.keys(s.sources).length,'repository pins,',docs.size,'source documents.')
