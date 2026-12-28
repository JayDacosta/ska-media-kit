(()=>{
 const kit=document.querySelector('#ska-kit');
 const buttons=kit.querySelectorAll('.platforms button');
 for(const btn of buttons)btn.addEventListener('click',()=>{
   const open=btn.getAttribute('aria-expanded')==='false';
   for(const b of buttons){
     const on=b===btn&&open;
     b.setAttribute('aria-expanded',String(on));
     b.querySelector('span').textContent=on?'−':'＋';
     document.getElementById(b.getAttribute('aria-controls')).hidden=!on;
   }
 });
 if(!window.IntersectionObserver||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const io=new IntersectionObserver(entries=>entries.forEach(({target:e,isIntersecting})=>{
   if(!isIntersecting)return;
   io.unobserve(e);
   if(e.tagName!=='STRONG'){e.classList.add('run');return}
   const final=e.textContent,n=parseFloat(final.replaceAll(',','')),start=performance.now();
   if(!Number.isFinite(n))return;
   e.setAttribute('aria-label',final);
   function tick(now){
     const t=Math.min(1,Math.max(0,(now-start)/1300));
     e.textContent=t===1?final:(final.startsWith('+')?'+':'')+(n*(1-(1-t)**3)).toLocaleString('en-US',{maximumFractionDigits:final.includes('.')?1:0})+(final.endsWith('K')?'K':'');
     if(t<1)requestAnimationFrame(tick)
   }
   requestAnimationFrame(tick)
 }),{threshold:.2});
 kit.querySelectorAll('.count,.following strong,.numbers strong,.track,.agebars').forEach(e=>io.observe(e))
})();
for(const btn of document.querySelectorAll('#ska-kit .toggle button')){
 btn.onclick=()=>{
   for(const b of btn.parentElement.children){
     b.setAttribute('aria-pressed',String(b===btn));
     document.getElementById(b.getAttribute('aria-controls')).hidden=b!==btn;
   }
 };
}
