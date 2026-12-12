const g="modulepreload",A=function(y,s){return new URL(y,s).href},a={},m=function(s,f,d){let w=Promise.resolve();if(f&&f.length>0){let r=function(t){return Promise.all(t.map(n=>Promise.resolve(n).then(o=>({status:"fulfilled",value:o}),o=>({status:"rejected",reason:o}))))};const e=document.getElementsByTagName("link"),l=document.querySelector("meta[property=csp-nonce]"),c=(l==null?void 0:l.nonce)||(l==null?void 0:l.getAttribute("nonce"));w=r(f.map(t=>{if(t=A(t,d),t in a)return;a[t]=!0;const n=t.endsWith(".css"),o=n?'[rel="stylesheet"]':"";if(!!d)for(let h=e.length-1;h>=0;h--){const x=e[h];if(x.href===t&&(!n||x.rel==="stylesheet"))return}else if(document.querySelector(`link[href="${t}"]${o}`))return;const i=document.createElement("link");if(i.rel=n?"stylesheet":g,n||(i.as="script"),i.crossOrigin="",i.href=t,c&&i.setAttribute("nonce",c),document.head.appendChild(i),n)return new Promise((h,x)=>{i.addEventListener("load",h),i.addEventListener("error",()=>x(new Error(`Unable to preload CSS for ${t}`)))})}))}function k(r){const e=new Event("vite:preloadError",{cancelable:!0});if(e.payload=r,window.dispatchEvent(e),!e.defaultPrevented)throw r}return w.then(r=>{for(const e of r||[])e.status==="rejected"&&k(e.reason);return s().catch(k)})},B=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1500 -1300 8170 8900" width="100mm" height="108.94mm" font-family="Manrope, sans-serif"><rect x="3980" y="90" width="2350" height="3140" fill="#F3EEE5" id="z-camera1" class="zone"/>
<rect x="3980" y="3300" width="2350" height="2510" fill="#F3EEE5" id="z-camera2" class="zone"/>
<rect x="2530" y="90" width="1380" height="2190" fill="#E8EEF2" id="z-bagno" class="zone"/>
<rect x="90" y="2350" width="3820" height="3460" fill="#F6F1E8" id="z-giorno" class="zone"/>
<rect x="90" y="90" width="2370" height="2260" fill="#F6F1E8" id="z-cucina" class="zone"/>
<rect x="6330" y="0" width="90" height="5900" fill="#2A2D31"/>
<rect x="0" y="0" width="90" height="5900" fill="#2A2D31"/>
<rect x="0" y="0" width="6420" height="90" fill="#2A2D31"/>
<rect x="0" y="5810" width="6420" height="90" fill="#2A2D31"/>
<line x1="4335" y1="0" x2="4335" y2="5900" stroke="#21428F" stroke-width="14" stroke-dasharray="80 60" opacity=".5"/>
<line x1="2085" y1="0" x2="2085" y2="5900" stroke="#21428F" stroke-width="14" stroke-dasharray="80 60" opacity=".5"/>
<rect x="3980" y="3230" width="2350" height="70" fill="#2A2D31"/>
<rect x="3910" y="90" width="70" height="2140" fill="#2A2D31"/>
<rect x="3910" y="3130" width="70" height="370" fill="#2A2D31"/>
<rect x="3910" y="4330" width="70" height="1480" fill="#2A2D31"/>
<rect x="3380" y="2280" width="530" height="70" fill="#2A2D31"/>
<rect x="2460" y="90" width="70" height="2260" fill="#2A2D31"/>
<rect x="2530" y="880" width="1380" height="40" fill="#2A2D31"/>
<rect x="6330" y="1100" width="90" height="930" fill="#fff"/>
<line x1="6375" y1="1100" x2="6375" y2="2030" stroke="#5BA8D6" stroke-width="22"/>
<rect x="4790" y="5810" width="930" height="90" fill="#fff"/>
<line x1="5720" y1="5855" x2="4790" y2="5855" stroke="#5BA8D6" stroke-width="22"/>
<rect x="3030" y="0" width="500" height="90" fill="#fff"/>
<line x1="3530" y1="45" x2="3030" y2="45" stroke="#5BA8D6" stroke-width="22"/>
<rect x="510" y="0" width="930" height="90" fill="#fff"/>
<line x1="1440" y1="45" x2="510" y2="45" stroke="#5BA8D6" stroke-width="22"/>
<rect x="0" y="4000" width="90" height="930" fill="#fff"/>
<line x1="45" y1="4000" x2="45" y2="4930" stroke="#5BA8D6" stroke-width="22"/>
<rect x="0" y="1000" width="90" height="930" fill="#fff"/>
<line x1="45" y1="1000" x2="45" y2="1930" stroke="#5BA8D6" stroke-width="22"/>
<rect x="2535" y="5810" width="1400" height="90" fill="#fff"/>
<line x1="3935" y1="5900" x2="3935" y2="6550" stroke="#2A2D31" stroke-width="16"/>
<path d="M3935 6550 A650 650 0 0 1 3285 5900" fill="none" stroke="#2A2D31" stroke-width="8" stroke-dasharray="30 25"/>
<line x1="2535" y1="5900" x2="2535" y2="6550" stroke="#2A2D31" stroke-width="16"/>
<path d="M2535 6550 A650 650 0 0 0 3185 5900" fill="none" stroke="#2A2D31" stroke-width="8" stroke-dasharray="30 25"/>
<path d="M3910 2230 A900 900 0 0 0 3010 3130" fill="none" stroke="#2A2D31" stroke-width="8" stroke-dasharray="30 25"/>
<line x1="3910" y1="3130" x2="3010" y2="3130" stroke="#2A2D31" stroke-width="16"/>
<path d="M3910 4330 A900 900 0 0 1 3010 3430" fill="none" stroke="#2A2D31" stroke-width="8" stroke-dasharray="30 25"/>
<line x1="3910" y1="3430" x2="3010" y2="3430" stroke="#2A2D31" stroke-width="16"/>
<path d="M3380 2350 A750 750 0 0 1 2630 3100" fill="none" stroke="#2A2D31" stroke-width="8" stroke-dasharray="30 25"/>
<line x1="2630" y1="2350" x2="2630" y2="3100" stroke="#2A2D31" stroke-width="16"/>
<rect x="4380" y="170" width="1600" height="2000" rx="40" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="5250" y="170" width="680" height="420" rx="60" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="4450" y="170" width="680" height="420" rx="60" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="6000" y="110" width="300" height="420" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="4050" y="110" width="300" height="420" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="4780" y="3750" width="1400" height="2000" rx="40" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="5530" y="5270" width="600" height="420" rx="60" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="4850" y="5270" width="600" height="420" rx="60" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="4410" y="5370" width="300" height="420" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="2600" y="130" width="1250" height="710" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="3620" y="1130" width="250" height="420" rx="40" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<ellipse cx="3390" cy="1340" rx="260" ry="190" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="3410" y="1680" width="460" height="600" rx="30" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<ellipse cx="3650" cy="1980" rx="140" ry="200" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<polygon points="1840,90 1840,2160 1240,2160 1240,690 90,690 90,90" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="1400" y="170" width="380" height="480" rx="30" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<circle cx="740" cy="390" r="90" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<circle cx="460" cy="390" r="90" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<circle cx="1585" cy="4400" r="480" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="170" y="3410" width="820" height="2300" rx="60" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<rect x="170" y="3410" width="220" height="2300" fill="#fff" stroke="#8C8F94" stroke-width="12"/>
<text x="5120" y="1500" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Camera</text>
<text x="5120" y="1720" text-anchor="middle" font-size="160" font-weight="500" fill="#5F646B">matrimoniale</text>
<text x="5120" y="4500" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Camera</text>
<text x="3220" y="1000" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Bagno</text>
<text x="3120" y="4250" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Ingresso</text>
<text x="770" y="1300" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Cucina</text>
<text x="920" y="3800" text-anchor="middle" font-size="200" font-weight="700" fill="#21428F">Soggiorno</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="0" y1="-1050" x2="6420" y2="-1050"/><line x1="0" y1="-1140" x2="0" y2="-960"/><line x1="6420" y1="-1140" x2="6420" y2="-960"/><line x1="-50" y1="-1000" x2="50" y2="-1100" stroke-width="22"/><line x1="6370" y1="-1000" x2="6470" y2="-1100" stroke-width="22"/></g><text x="3210.0" y="-1110" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F">6420</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="4335" y1="-500" x2="6420" y2="-500"/><line x1="4335" y1="-590" x2="4335" y2="-410"/><line x1="6420" y1="-590" x2="6420" y2="-410"/><line x1="4285" y1="-450" x2="4385" y2="-550" stroke-width="22"/><line x1="6370" y1="-450" x2="6470" y2="-550" stroke-width="22"/></g><text x="5377.5" y="-560" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F">2085</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="2085" y1="-500" x2="4335" y2="-500"/><line x1="2085" y1="-590" x2="2085" y2="-410"/><line x1="4335" y1="-590" x2="4335" y2="-410"/><line x1="2035" y1="-450" x2="2135" y2="-550" stroke-width="22"/><line x1="4285" y1="-450" x2="4385" y2="-550" stroke-width="22"/></g><text x="3210.0" y="-560" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F">2250</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="0" y1="-500" x2="2085" y2="-500"/><line x1="0" y1="-590" x2="0" y2="-410"/><line x1="2085" y1="-590" x2="2085" y2="-410"/><line x1="-50" y1="-450" x2="50" y2="-550" stroke-width="22"/><line x1="2035" y1="-450" x2="2135" y2="-550" stroke-width="22"/></g><text x="1042.5" y="-560" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F">2085</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="-1100" y1="0" x2="-1100" y2="5900"/><line x1="-1190" y1="0" x2="-1010" y2="0"/><line x1="-1190" y1="5900" x2="-1010" y2="5900"/><line x1="-1150" y1="50" x2="-1050" y2="-50" stroke-width="22"/><line x1="-1150" y1="5950" x2="-1050" y2="5850" stroke-width="22"/></g><text x="-1160" y="2950.0" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F" transform="rotate(-90 -1160 2950.0)">5900</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="-550" y1="0" x2="-550" y2="3265.0"/><line x1="-640" y1="0" x2="-460" y2="0"/><line x1="-640" y1="3265.0" x2="-460" y2="3265.0"/><line x1="-600" y1="50" x2="-500" y2="-50" stroke-width="22"/><line x1="-600" y1="3315.0" x2="-500" y2="3215.0" stroke-width="22"/></g><text x="-610" y="1632.5" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F" transform="rotate(-90 -610 1632.5)">3020</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="-550" y1="3265.0" x2="-550" y2="5900"/><line x1="-640" y1="3265.0" x2="-460" y2="3265.0"/><line x1="-640" y1="5900" x2="-460" y2="5900"/><line x1="-600" y1="3315.0" x2="-500" y2="3215.0" stroke-width="22"/><line x1="-600" y1="5950" x2="-500" y2="5850" stroke-width="22"/></g><text x="-610" y="4582.5" text-anchor="middle" font-size="175" font-weight="600" fill="#8A6B3F" transform="rotate(-90 -610 4582.5)">2320</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="3980" y1="6320" x2="6330" y2="6320"/><line x1="3980" y1="6230" x2="3980" y2="6410"/><line x1="6330" y1="6230" x2="6330" y2="6410"/><line x1="3930" y1="6370" x2="4030" y2="6270" stroke-width="22"/><line x1="6280" y1="6370" x2="6380" y2="6270" stroke-width="22"/></g><text x="5155.0" y="6260" text-anchor="middle" font-size="150" font-weight="600" fill="#8A6B3F">2440</text>
<g stroke="#8A6B3F" stroke-width="12"><line x1="90" y1="6320" x2="2460" y2="6320"/><line x1="90" y1="6230" x2="90" y2="6410"/><line x1="2460" y1="6230" x2="2460" y2="6410"/><line x1="40" y1="6370" x2="140" y2="6270" stroke-width="22"/><line x1="2410" y1="6370" x2="2510" y2="6270" stroke-width="22"/></g><text x="1275.0" y="6260" text-anchor="middle" font-size="150" font-weight="600" fill="#8A6B3F">2350</text>
<text x="3220" y="1500" text-anchor="middle" font-size="140" font-weight="600" fill="#8A6B3F">2200 × 1380</text>
<text x="1540" y="1530" text-anchor="middle" font-size="140" font-weight="600" fill="#8A6B3F">2080 × 1750</text>
<g><path d="M3235 7080 V6230" stroke="#8CCB3A" stroke-width="70" stroke-linecap="round"/><path d="M3005 6460 L3235 6150 L3465 6460" fill="none" stroke="#8CCB3A" stroke-width="70" stroke-linecap="round" stroke-linejoin="round"/><text x="3235" y="7380" text-anchor="middle" font-size="230" font-weight="800" fill="#8CCB3A" letter-spacing="40">INGRESSO</text></g>
<text x="6420" y="6900" text-anchor="end" font-size="140" font-weight="600" fill="#5BA8D6">finestre 930 mm</text>
<g transform="translate(0,6720)"><rect x="0" y="0" width="1000" height="40" fill="#2A2D31"/><rect x="1000" y="0" width="1000" height="40" fill="#fff" stroke="#2A2D31" stroke-width="10"/><text x="0" y="230" font-size="140" fill="#5F646B">0</text><text x="1000" y="230" font-size="140" fill="#5F646B" text-anchor="middle">1 m</text><text x="2000" y="230" font-size="140" fill="#5F646B" text-anchor="middle">2 m</text></g></svg>`;export{m as _,B as p};
