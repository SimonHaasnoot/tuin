// Als de browser geen 3D wil starten: uitleg, opnieuw proberen en de gerenderde beelden per versie.
const V=new URL(import.meta.url).search;
const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
export async function geen3D(vastgelopen){
  if(document.querySelector('#geen3d'))return;
  document.body.classList.add('geen3d');document.querySelector('#laden').classList.add('weg');
  const versies=await(await fetch('versies.json'+V)).json(),h=location.hash.slice(1).split('-')[0];
  const kies=el('select',{id:'g-versie'},...versies.map(v=>el('option',{value:v.id,textContent:v.naam,selected:v.id===h})));
  if(!versies.some(v=>v.id===h))kies.value='v6';
  const beelden=el('div',{id:'g-beelden'}),tekst=el('p');
  const toon=()=>{const v=versies.find(v=>v.id===kies.value);tekst.textContent=v.tekst;history.replaceState(null,'','#'+v.id);
    beelden.replaceChildren(...v.beelden.map((n,i)=>{const s=`assets/beelden/${n}.webp${V}`;return el('a',{href:s,target:'_blank',rel:'noopener'},el('img',{src:s,loading:'lazy',alt:`Beeld ${i+1} van ${v.naam}`}))}))};
  kies.onchange=toon;
  const knop=el('button',{textContent:'Opnieuw proberen',id:'g-opnieuw'});knop.onclick=()=>{const u=new URL(location.href);u.searchParams.set('licht','');location.assign(u.href);if(u.href===location.href)location.reload()};
  document.body.append(el('main',{id:'geen3d'},
    el('h1',{textContent:vastgelopen?'De 3D-weergave is gestopt':'De 3D-weergave start niet'}),
    el('p',{textContent:'Je browser geeft de tuin nu geen toegang tot de videokaart. Dit helpt meestal:'}),
    el('ol',{},el('li',{textContent:'Sluit de browser helemaal af en open de tuin opnieuw.'}),
      el('li',{textContent:'Kwam je hier via een andere app, zoals WhatsApp? Open de link dan in Chrome, Edge of Safari.'}),
      el('li',{textContent:'Zet in Chrome of Edge bij Instellingen, Systeem de optie voor grafische of hardwareversnelling aan en start de browser opnieuw.'})),
    knop,el('h2',{textContent:'Bekijk intussen de beelden'}),el('label',{htmlFor:'g-versie',textContent:'Versie'}),kies,tekst,beelden));toon();
}
