(function(){
  var bar=document.querySelector(".mbar"); if(!bar) return;
  if(!("IntersectionObserver" in window)){bar.classList.add("on");return}
  var seen=new Map();
  function update(){var any=false;seen.forEach(function(v){if(v)any=true});bar.classList.toggle("on",!any)}
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      seen.set(e.target,e.isIntersecting);
    });
    update();
  }, {rootMargin:"0px 0px -64px 0px"});
  document.querySelectorAll(".hero-cta,.card .btn,.close .btn").forEach(function(el){io.observe(el)});
})();
