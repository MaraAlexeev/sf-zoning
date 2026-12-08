(() => {
  const el = id => document.getElementById(id);
  const {years, events} = JSON.parse(el('data').textContent);
  const metrics = [
    ['value', 'What were homes worth?', 'Median value estimated by owners of the homes they live in.', 'line'],
    ['rent', 'What did renters pay?', 'Median monthly rent including utilities, among households paying cash rent.', 'line'],
    ['occupancy', 'How many homes were occupied?', 'Share of all homes with residents. A vacant home may be unavailable to rent.', 'line'],
    ['built', 'How many new homes were built?', 'Homes finished in new construction each year. Conversions and demolitions are counted separately.', 'bar'],
    ['age', 'How old were the homes?', 'Average age in years, weighted by homes in residential assessor records with usable construction dates. Two extreme entries are excluded.', 'line'],
    ['homeless', 'How many people had no home?', 'Each dot counts sheltered and unsheltered people on one night. In January 2026 the count was 7,973.', 'dots']
  ];
  const format = (key, n) => {
    if (n == null) return 'No figure';
    if (key === 'occupancy') return n.toFixed(1) + '%';
    if (key === 'age') return n.toFixed(1) + ' years';
    return (['rent','value'].includes(key) ? '$' : '') + n.toLocaleString('en-US');
  };
  const make = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };
  const svgNode = (parent, tag, attrs, text) => {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
    if (text != null) node.textContent = text;
    parent.append(node);
    return node;
  };
  const dateLabel = e => new Date(e.date+'T12:00:00Z').toLocaleDateString('en-US',
    {month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
  const atDate = e => {
    const y = +e.date.slice(0,4), start = Date.UTC(y,0,1);
    return y + (Date.parse(e.date)-start)/(Date.UTC(y+1,0,1)-start);
  };
  let current = events.find(e=>e.id===location.hash.slice(1)) || events.find(e=>e.id===new URLSearchParams(location.search).get('law')) || events.find(e=>e.id==='fourplex');
  let year = +el('year').value;
  const list = metrics.map(([key,title,desc,kind])=>{
    const box = make('article','metric'), reading=make('p','reading'), compare=make('div','comparison');
    box.id='plot-'+key;
    const description=make('p','description',desc);
    box.append(make('h3','',title),description,reading);
    const svg=svgNode(box,'svg',{role:'img'});
    box.append(compare);
    el('plots').append(box);
    const m={key,title,desc,kind,box,svg,description,reading,compare};
    function point(e){
      const r=svg.getBoundingClientRect();
      const x=(e.clientX-r.left)*m.width/r.width;
      inspect(Math.max(2006,Math.min(2026,Math.round(2006+(x-m.left)*20/(m.right-m.left)))));
    }
    svg.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')point(e)});
    svg.addEventListener('click',point);
    return m;
  });
  function inspect(y){
    year=y;
    el('year').value=y;
    el('readout').value=y;
    for(const m of list){
      if(!m.cursor)continue;
      const a=years[y-2006], v=a[m.field], x=m.x(y);
      m.cursor.setAttribute('transform','translate('+x+',0)');
      m.dot.setAttribute('visibility',v==null?'hidden':'visible');
      if(v!=null)m.dot.setAttribute('cy',m.y(v));
      let extra='';
      if(v!=null && m.key==='homeless')extra=' · '+format('',a.sheltered)+' sheltered';
      if(v!=null && m.key==='age')extra=' · '+format('',a.age_units)+' units';
      if(v!=null && m.key==='occupancy')extra=' · '+format('',a.occupied)+' occupied';
      if(v!=null && ['rent','value'].includes(m.key)){
        const moe=a[m.key+'_moe'+(m.field.endsWith('_real')?'_real':'')];
        extra=' ± '+format(m.key,moe);
      }
      m.reading.textContent=y+' · '+format(m.key,v)+extra;
    }
  }
  function draw(m){
    const {key,svg,kind}=m, money=['value','rent'].includes(key);
    const real=money && el('money').value==='real';
    const field=m.field=key+(real?'_real':'');
    const unit=real?'2025 dollars':'dollars of each year';
    m.description.textContent=m.desc+(money?' In '+unit+' with 90% margins of error.':'');
    const data=years.filter(a=>a[field]!=null);
    const w=m.width=Math.max(240,Math.round(svg.getBoundingClientRect().width));
    const left=m.left=key==='value'?62:55, right=m.right=w-16, top=20, bottom=177;
    const x=m.x=t=>left+(t-2006)*(right-left)/20;
    const step={value:250000,rent:500,occupancy:3,built:1000,age:4,homeless:2000}[key];
    const low=kind==='line'?Math.floor(Math.min(...data.map(a=>a[field]))/step)*step:0;
    const high=Math.ceil(Math.max(...data.map(a=>a[field]))/step)*step;
    const y=m.y=v=>bottom-(bottom-top)*(v-low)/(high-low);
    svg.replaceChildren();
    svg.setAttribute('viewBox','0 0 '+w+' 215');
    const first=data[0], last=data[data.length-1];
    const name=m.title+' '+first.year+' '+format(key,first[field])+', '+last.year+' '+format(key,last[field])+
      (money?', in '+unit:'')+'. Marker at '+dateLabel(current)+'. Annual values in the table or year slider.';
    svg.setAttribute('aria-label',name);
    const line=(x1,y1,x2,y2,color,attrs={})=>svgNode(svg,'line',{x1,y1,x2,y2,stroke:color,...attrs});
    const label=(xx,yy,t,anchor='middle',fill='#395755')=>svgNode(svg,'text',{x:xx,y:yy,'text-anchor':anchor,'font-size':12,fill},t);
    for(let v=low;v<=high;v+=step){
      line(left,y(v),right,y(v),'#ced6ce');
      const t=key==='value'?'$'+(v/1e6).toFixed(2)+'m':key==='age'?v:format(key,v).replace('.0%','%');
      label(left-8,y(v)+4,t,'end');
    }
    for(const t of (w<370?[2006,2016,2026]:[2006,2011,2016,2021,2026]))label(x(t),200,t);
    const teal='#00685c',rust='#a64019';
    data.forEach((a,i)=>{
      const prev=data[i-1], xx=x(a.year), yy=y(a[field]);
      if(kind==='line' && prev && prev.year+1===a.year)line(x(prev.year),y(prev[field]),xx,yy,teal,{'stroke-width':2.6});
      const bw=(right-left)/29;
      const mark=kind==='bar'?svgNode(svg,'rect',{x:xx-bw/2,y:yy,width:bw,height:bottom-yy,fill:teal}):
        svgNode(svg,'circle',{cx:xx,cy:yy,r:kind==='dots'?4.6:2.8,fill:teal});
      svgNode(mark,'title',{},a.year+' · '+format(key,a[field]));
    });
    const marker=x(atDate(current));
    line(marker,top-4,marker,bottom+3,rust,{'stroke-width':2.3,'stroke-dasharray':'5 3','pointer-events':'none'});
    label(marker,11,current.date.slice(0,4),marker>right-20?'end':'middle',rust);
    m.cursor=svgNode(svg,'g',{'pointer-events':'none'});
    svgNode(m.cursor,'line',{x1:0,x2:0,y1:top,y2:bottom,stroke:'#17363a','stroke-opacity':.38});
    m.dot=svgNode(m.cursor,'circle',{cx:0,r:5.2,fill:'#fff',stroke:teal,'stroke-width':2.8});
    const pivot=+current.date.slice(0,4);
    const before=data.filter(a=>a.year<pivot).pop(), after=data.find(a=>a.year>pivot);
    m.compare.replaceChildren();
    for(const [title,a] of [['Before',before],['After',after]]){
      const c=make('div','',title+(a?' · '+a.year:''));
      c.append(make('b','',a?format(key,a[field]):'No '+(title==='After'?'later':'earlier')+' figure'));
      m.compare.append(c);
    }
  }
  function update(){
    el('law').value=el('chart-law').value=current.id;
    for(const e of events)el(e.id).hidden=e.id!==current.id;
    document.querySelectorAll('.timeline button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.id===current.id)));
    el('chosen').textContent=current.label+' · '+dateLabel(current);
    list.forEach(draw);
    inspect(year);
  }
  function select(id,fromChart=false){
    const event=events.find(e=>e.id===id);
    if(!event)return;
    current=event;
    const top=el('trends').getBoundingClientRect().top;
    update();
    if(fromChart)window.scrollBy(0,el('trends').getBoundingClientRect().top-top);
    history.replaceState(null,'','?law='+id+'#'+(fromChart?'trends':'choose'));
  }
  for(const e of events){
    const b=make('button','',e.date.slice(0,4));
    b.append(make('span','',e.label));
    b.type='button';b.dataset.id=e.id;
    b.setAttribute('aria-label',e.date.slice(0,4)+' '+e.label);
    b.addEventListener('click',()=>select(e.id));
    document.querySelector('.timeline').append(b);
  }
  el('year').oninput=e=>inspect(+e.target.value);
  el('law').onchange=e=>select(e.target.value);
  el('chart-law').onchange=e=>select(e.target.value,true);
  el('money').onchange=update;
  window.addEventListener('hashchange',()=>{
    const e=events.find(e=>e.id===location.hash.slice(1));
    if(e){current=e;update();el(e.id).scrollIntoView()}
  });
  el('choose').hidden=el('explore').hidden=false;
  update();
  let lastWidth=innerWidth;
  window.addEventListener('resize',()=>{if(innerWidth!==lastWidth){lastWidth=innerWidth;update()}});
})();
