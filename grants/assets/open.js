/* Open grants: filter by who you are, sort, drop passed deadlines, share. Works without it: every grant is listed. */
(function(){
  var list=document.getElementById('grants'),form=document.getElementById('finder');
  if(!list||!form)return;
  var items=[].slice.call(list.querySelectorAll('.grant'));
  var today=new Date();today.setHours(0,0,0,0);
  var fmt=function(d){return d.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'})};
  // Take down any grant whose last listed deadline has passed; show the next upcoming date for the rest.
  items=items.filter(function(li){
    var ds=(li.getAttribute('data-dates')||'').trim();
    if(!ds)return true;
    var next=null;
    ds.split(/\s+/).forEach(function(s){var p=s.split('-'),d=new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));var local=new Date(+p[0],+p[1]-1,+p[2]);if(local>=today&&(!next||d<next.u))next={u:d,l:local};});
    if(!next){li.parentNode.removeChild(li);return false;}
    li.setAttribute('data-next',next.u.toISOString().slice(0,10));
    var days=Math.round((next.l-today)/864e5);
    var dd=li.querySelector('.dl-date dd');
    if(dd&&ds.split(/\s+/)[0]!==li.getAttribute('data-next'))dd.textContent=fmt(next.u);
    if(dd){var s=document.createElement('span');s.className='left';s.textContent=days===0?'Due today':days===1?'Due tomorrow':days+' days left';dd.appendChild(s);}
    return true;
  });
  var rank={date:0,any:1,cycle:2};
  var sortSel=document.getElementById('sort'),count=document.getElementById('count');
  function current(){var r=form.querySelector('input[name=for]:checked');return r?r.value:'all'}
  function apply(push){
    var who=current(),how=sortSel.value,shown=0;
    var sorted=items.slice().sort(function(a,b){
      if(how==='name')return a.dataset.name.localeCompare(b.dataset.name);
      if(how==='amount'){var x=+a.dataset.max||-1,y=+b.dataset.max||-1;if(x!==y)return y-x;return a.dataset.name.localeCompare(b.dataset.name)}
      var ra=rank[a.dataset.when],rb=rank[b.dataset.when];if(ra!==rb)return ra-rb;
      var na=a.dataset.next||'',nb=b.dataset.next||'';if(na!==nb)return na<nb?-1:1;
      return a.dataset.name.localeCompare(b.dataset.name);
    });
    sorted.forEach(function(li){list.appendChild(li);var on=who==='all'||(' '+li.dataset.for+' ').indexOf(' '+who+' ')>-1;li.hidden=!on;if(on)shown++;});
    var lbl=form.querySelector('input[name=for]:checked').parentNode.textContent.trim();
    count.textContent='Showing '+shown+' of '+items.length+' grants'+(who==='all'?'':' for '+lbl.toLowerCase())+'.';
    if(push&&history.replaceState){var u=new URL(location.href);if(who==='all')u.searchParams.delete('for');else u.searchParams.set('for',who);if(how==='deadline')u.searchParams.delete('sort');else u.searchParams.set('sort',how);u.hash='';history.replaceState(null,'',u)}
  }
  var q=new URLSearchParams(location.search),f=q.get('for'),s=q.get('sort');
  if(f){var r=form.querySelector('input[name=for][value="'+f+'"]');if(r)r.checked=true}
  if(s&&sortSel.querySelector('option[value="'+s+'"]'))sortSel.value=s;
  form.addEventListener('change',function(){apply(true)});
  form.hidden=false;
  apply(false);
  if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t){t.hidden=false;t.scrollIntoView()}}
  function share(url,title,btn){
    if(navigator.share){navigator.share({title:title,url:url}).catch(function(){});return}
    var done=function(){count.textContent='Link copied: '+title+'.'};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(done,function(){prompt('Copy this link',url)})}else{prompt('Copy this link',url)}
  }
  document.getElementById('sharelist').addEventListener('click',function(){var u=new URL(location.href);u.hash='';share(u.toString(),document.title,this)});
  [].forEach.call(list.querySelectorAll('.sharebtn'),function(b){b.hidden=false;b.addEventListener('click',function(){var u=new URL(location.href);u.search='';u.hash=b.dataset.share;share(u.toString(),b.closest('.grant').dataset.name+' | Grants for Real',b)})});
})();
