import {useEffect, useRef} from 'react'
import {createChart, CandlestickSeries, ColorType} from 'lightweight-charts'
export default function PriceChart({data}) {
 const host=useRef(null)
 useEffect(()=>{
  if(!host.current || !data?.length) return
  const chart=createChart(host.current,{width:host.current.clientWidth,height:330,layout:{background:{type:ColorType.Solid,color:'#101827'},textColor:'#8290a7'},grid:{vertLines:{color:'#1d293b'},horzLines:{color:'#1d293b'}},rightPriceScale:{borderColor:'#263449'},timeScale:{borderColor:'#263449',timeVisible:true},crosshair:{mode:1}})
  const series=chart.addSeries(CandlestickSeries,{upColor:'#20c997',downColor:'#ff647c',borderUpColor:'#20c997',borderDownColor:'#ff647c',wickUpColor:'#20c997',wickDownColor:'#ff647c'})
  series.setData(data.map(x=>({...x,time:x.time}))); chart.timeScale().fitContent()
  const observer=new ResizeObserver(entries=>{if(entries[0]) chart.applyOptions({width:entries[0].contentRect.width})})
  observer.observe(host.current)
  return ()=>{observer.disconnect();chart.remove()}
 },[data])
 return <div ref={host} className="chart-host" />
}
