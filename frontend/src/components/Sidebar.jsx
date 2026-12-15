import {Search,Plus,Star,Activity} from 'lucide-react'
import {useMemo,useState} from 'react'
import {money} from '../lib/api'
export default function Sidebar({items,selected,onSelect,onAdd,onRemove}){
 const [query,setQuery]=useState('')
 const filtered=useMemo(()=>items.filter(x=>x.symbol.toLowerCase().includes(query.toLowerCase())||x.name.toLowerCase().includes(query.toLowerCase())),[items,query])
 return <aside className="sidebar"><div className="side-heading"><div><span className="eyebrow">YOUR MARKETS</span><h3>Watchlist <span className="count">{items.length}</span></h3></div><button className="icon-btn" onClick={onAdd} title="Add stock"><Plus size={17}/></button></div>
 <div className="search-box"><Search size={15}/><input placeholder="Search ticker..." value={query} onChange={e=>setQuery(e.target.value)}/></div>
 <div className="watch-list">{filtered.map(x=><div key={x.symbol} className={`watch-item ${selected===x.symbol?'selected':''}`}><button className="watch-main" onClick={()=>onSelect(x.symbol)}><div className="ticker-icon">{x.symbol.slice(0,1)}</div><div className="ticker-meta"><b>{x.symbol}</b><small>{x.name}</small></div><div className="ticker-price"><b>{money(x.price)}</b><small className={x.change_percent>=0?'positive':'negative'}>{x.change_percent>=0?'+':''}{x.change_percent}%</small></div></button><button className="remove-watch" onClick={()=>onRemove(x.symbol)} title="Remove">×</button></div>)}</div>
 <div className="sidebar-foot"><Activity size={14}/><span>Market data · {items[0]?.source||'Demo mode'}</span></div></aside>
}
