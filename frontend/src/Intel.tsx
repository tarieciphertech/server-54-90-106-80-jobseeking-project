import { FormEvent, useCallback, useEffect, useMemo, useState } from 'react';
import { Activity, Bookmark, BriefcaseBusiness, Check, Clock3, ExternalLink, Filter, LogOut, RefreshCw, Search, ShieldAlert, Sparkles, Target, X } from 'lucide-react';
import './intel.css';

const API = (import.meta.env.VITE_API_BASE_URL || 'https://api.jobboard.co.zw').replace(/\/$/, '');
const MARKET_OPTIONS = ['Zimbabwe', 'Botswana'];
const CATEGORY_OPTIONS = ['Software development', 'IT support', 'Cybersecurity', 'Networking', 'Remote tech jobs', 'Graduate trainee programmes', 'Internships', 'Any job opportunity'];
type Preferences = { markets:string[]; categories:string[]; keywords:string };
type Opportunity = { id:number; title:string; description:string; category:string; location:string; employment_type:string; salary_text:string|null; application_url:string|null; deadline_at:string|null; first_seen_at:string; publication_status:string; risk_level:string; extraction_confidence:number; source_name:string|null; source_url:string|null; relevance_score:number; match_reasons:string[]; saved:boolean };

export default function Intel(){
  const [token,setToken]=useState(()=>sessionStorage.getItem('cypher_admin_token')||'');
  const [email,setEmail]=useState(''); const [password,setPassword]=useState('');
  const [error,setError]=useState(''); const [busy,setBusy]=useState(false);
  const [prefs,setPrefs]=useState<Preferences>({markets:MARKET_OPTIONS,categories:CATEGORY_OPTIONS,keywords:''});
  const [items,setItems]=useState<Opportunity[]>([]); const [query,setQuery]=useState('');
  const [tab,setTab]=useState<'all'|'saved'>('all'); const [notice,setNotice]=useState('');
  const request=useCallback(async(path:string,options:RequestInit={})=>{
    const response=await fetch(API+'/api/v1'+path,{...options,headers:{'Content-Type':'application/json',Authorization:'Bearer '+token,...(options.headers||{})}});
    const body=await response.json().catch(()=>({}));
    if(response.status===401)throw new Error('Your session has expired. Please sign in again.');
    if(!response.ok)throw new Error(body.detail||'Request failed');
    return body;
  },[token]);
  const load=useCallback(async()=>{
    if(!token)return; setBusy(true);setError('');
    try{const [p,j]=await Promise.all([request('/intel/preferences'),request('/intel/opportunities')]);setPrefs(p);setItems(j);}
    catch(err){setError(err instanceof Error?err.message:'Could not load your vacancy radar.');}
    finally{setBusy(false);}
  },[token,request]);
  useEffect(()=>{if(token)load();},[token,load]);
  async function login(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{const response=await fetch(API+'/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password})});const body=await response.json();if(!response.ok)throw new Error(body.detail||'Sign in failed');sessionStorage.setItem('cypher_admin_token',body.access_token);sessionStorage.setItem('cypher_admin_role',body.role);setToken(body.access_token);setPassword('');}catch(err){setError(err instanceof Error?err.message:'Sign in failed');}finally{setBusy(false);}}
  function logout(){sessionStorage.removeItem('cypher_admin_token');sessionStorage.removeItem('cypher_admin_role');setToken('');setItems([]);}
  function toggle(list:string[],value:string){return list.includes(value)?list.filter(x=>x!==value):[...list,value];}
  async function savePreferences(){setBusy(true);setError('');setNotice('');try{const saved=await request('/intel/preferences',{method:'PUT',body:JSON.stringify(prefs)});setPrefs(saved);const results=await request('/intel/opportunities');setItems(results);setNotice('Your vacancy radar preferences have been saved.');}catch(err){setError(err instanceof Error?err.message:'Could not save preferences.');}finally{setBusy(false);}}
  async function search(e?:FormEvent){e?.preventDefault();setBusy(true);setError('');try{const results=await request('/intel/opportunities'+(query.trim()?'?q='+encodeURIComponent(query.trim()):''));setItems(results);}catch(err){setError(err instanceof Error?err.message:'Search failed.');}finally{setBusy(false);}}
  async function act(id:number,action:'saved'|'dismissed'|'clear'){setError('');try{await request('/intel/jobs/'+id+'/action',{method:'PUT',body:JSON.stringify({action})});if(action==='dismissed'||action==='clear')setItems(old=>old.filter(x=>x.id!==id));else setItems(old=>old.map(x=>x.id===id?{...x,saved:true}:x));setNotice(action==='saved'?'Added to your saved opportunities.':action==='dismissed'?'Opportunity dismissed.':'Removed from saved opportunities.');}catch(err){setError(err instanceof Error?err.message:'Could not update opportunity.');}}
  const visible=useMemo(()=>items.filter(item=>tab==='saved'?item.saved:true),[items,tab]);
  const high=items.filter(x=>x.relevance_score>=75).length;
  const fresh=items.filter(x=>(Date.now()-new Date(x.first_seen_at).getTime())<48*60*60*1000).length;
  if(!token)return <main className="intel-login-wrap"><section className="intel-login"><div className="intel-mark">VR</div><div className="intel-kicker">CYPHER TECHNOLOGIES / PRIVATE TOOL</div><h1>Your vacancy radar.</h1><p>A private intelligence feed for opportunities across Zimbabwe, Botswana and remote technology roles.</p><form onSubmit={login}><label>Email address<input type="email" required value={email} onChange={e=>setEmail(e.target.value)} autoComplete="username"/></label><label>Password<input type="password" required value={password} onChange={e=>setPassword(e.target.value)} autoComplete="current-password"/></label>{error&&<div className="intel-error">{error}</div>}<button disabled={busy}>{busy?'Signing in…':'Open private radar'}</button></form><small>Restricted to your authorised JobBoard account.</small></section></main>;
  return <main className="intel-shell">
    <header className="intel-header"><a className="intel-brand" href="#/intel"><span className="intel-mark small">VR</span><span><b>VACANCY RADAR</b><small>PRIVATE INTELLIGENCE</small></span></a><div className="intel-head-actions"><a href="#/admin">Operations console</a><button onClick={load} disabled={busy}><RefreshCw size={15}/> Refresh</button><button onClick={logout}><LogOut size={15}/> Sign out</button></div></header>
    <section className="intel-hero"><div><div className="intel-kicker"><span className="intel-live-dot"/> AUTOMATED OPPORTUNITY DISCOVERY</div><h1>Find the opportunity.<br/><em>Before it passes you by.</em></h1><p>Your private feed collects, organises and ranks vacancies from enabled, permitted sources. No scrolling through feeds to catch every advert.</p></div><div className="intel-hero-icon"><Activity size={54}/><span>ALWAYS<br/>SCANNING</span></div></section>
    <section className="intel-stats"><article><BriefcaseBusiness/><b>{items.length}</b><span>Matching opportunities</span></article><article><Target/><b>{high}</b><span>High relevance · 75+</span></article><article><Clock3/><b>{fresh}</b><span>Discovered in 48 hours</span></article><article><Bookmark/><b>{items.filter(x=>x.saved).length}</b><span>Saved by you</span></article></section>
    {error&&<div className="intel-error">{error}</div>}{notice&&<div className="intel-notice"><Check size={15}/>{notice}<button onClick={()=>setNotice('')}><X size={13}/></button></div>}
    <div className="intel-layout">
      <aside className="intel-preferences"><div className="intel-panel-heading"><div className="intel-kicker">YOUR RADAR</div><h2>Discovery profile</h2><p>Choose what the engine should look for.</p></div>
        <div className="intel-pref-group"><b>Markets</b>{MARKET_OPTIONS.map(m=><label className="intel-check" key={m}><input type="checkbox" checked={prefs.markets.includes(m)} onChange={()=>setPrefs(p=>({...p,markets:toggle(p.markets,m)}))}/><span>{m}</span></label>)}</div>
        <div className="intel-pref-group"><b>Opportunity types</b>{CATEGORY_OPTIONS.map(c=><label className="intel-check" key={c}><input type="checkbox" checked={prefs.categories.includes(c)} onChange={()=>setPrefs(p=>({...p,categories:toggle(p.categories,c)}))}/><span>{c}</span></label>)}</div>
        <div className="intel-pref-group"><b>Extra search terms</b><textarea value={prefs.keywords} onChange={e=>setPrefs(p=>({...p,keywords:e.target.value}))} placeholder="e.g. Python, junior developer, systems administrator…"/></div>
        <button className="intel-save" disabled={busy||!prefs.markets.length||!prefs.categories.length} onClick={savePreferences}>Save discovery profile</button>
        <small className="intel-note">Your profile is private and saved to your account.</small>
      </aside>
      <section className="intel-feed"><div className="intel-feed-top"><div><div className="intel-kicker">LIVE COLLECTION / YOUR MATCHES</div><h2>Opportunity stream</h2><p>Every result keeps its original source so you can verify and apply.</p></div><span className="intel-feed-count">{visible.length} RESULTS</span></div>
        <form className="intel-search" onSubmit={search}><Search size={17}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search titles, employers, skills or locations"/><button disabled={busy}>Search</button></form>
        <div className="intel-tabs"><button className={tab==='all'?'active':''} onClick={()=>setTab('all')}>All opportunities</button><button className={tab==='saved'?'active':''} onClick={()=>setTab('saved')}>Saved ({items.filter(x=>x.saved).length})</button></div>
        {busy&&items.length===0?<div className="intel-empty"><Sparkles/><b>Preparing your opportunity feed…</b></div>:visible.length===0?<div className="intel-empty"><Filter/><b>{tab==='saved'?'No saved opportunities yet.':'No matching opportunities found yet.'}</b><span>Keep the discovery sources enabled and the radar will add new matches as they are collected.</span></div>:<div className="intel-opportunities">{visible.map(item=><article className="intel-opportunity" key={item.id}>
          <div className="intel-op-top"><span className="intel-category">{item.category}</span><span className={'intel-score '+(item.relevance_score>=75?'strong':item.relevance_score>=55?'medium':'low')}>{item.relevance_score}% MATCH</span></div>
          <h3>{item.title}</h3><div className="intel-meta">{item.location} <span>·</span> {item.employment_type} <span>·</span> {item.publication_status.replace('_',' ')}</div>
          <p>{item.description.slice(0,360)}{item.description.length>360?'…':''}</p>
          <div className="intel-reasons">{item.match_reasons.map(reason=><span key={reason}>{reason}</span>)}</div>
          {item.risk_level==='elevated'&&<div className="intel-risk"><ShieldAlert size={14}/> Potential scam indicators — verify carefully.</div>}
          <div className="intel-card-bottom"><small>{item.source_name||'Source pending'} · Seen {new Date(item.first_seen_at).toLocaleDateString()}{item.deadline_at?' · Closes '+new Date(item.deadline_at).toLocaleDateString():''}</small><div>{item.source_url&&<a href={item.source_url} target="_blank" rel="noreferrer">Original source <ExternalLink size={13}/></a>}{item.application_url&&item.application_url!==item.source_url&&<a href={item.application_url} target="_blank" rel="noreferrer">Apply <ExternalLink size={13}/></a>}<button className={item.saved?'saved':''} onClick={()=>act(item.id,item.saved?'clear':'saved')}><Bookmark size={13}/>{item.saved?'Saved':'Save'}</button><button className="dismiss" onClick={()=>act(item.id,'dismissed')}><X size={13}/>Dismiss</button></div></div>
        </article>)}</div>}
      </section>
    </div>
    <footer className="intel-footer">PRIVATE VACANCY RADAR · CYPHER TECHNOLOGIES <span>Source access remains subject to provider permissions. Verify every opportunity before applying.</span></footer>
  </main>;
}
