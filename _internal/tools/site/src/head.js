(function(d,n){var c=d.documentElement,s,p=((n.userAgentData&&n.userAgentData.platform)||n.platform||"").toLowerCase(),u=n.userAgent.toLowerCase(),
o=/iphone|ipad|android/.test(u)||/mac/.test(p)&&n.maxTouchPoints>1?"phone":/mac/.test(p)||/mac os x/.test(u)?"mac":/win/.test(p)||/windows/.test(u)?"win":"linux";
c.classList.add("js");c.dataset.os=o;c.dataset.show=o=="linux"?"win":o;
try{s=localStorage.getItem("theme")}catch(e){}if(s=="dark"||s=="light")c.dataset.theme=s;
if((n.language||"").slice(0,2).toLowerCase()=="pl"?c.lang=="en":c.lang=="pl"&&n.language)c.classList.add("other-lang")})(document,navigator);
