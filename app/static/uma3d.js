// UMA en 3D para la web: la misma cabeza del iPhone (casco naranja, visor, ojos de luz, antena y aro),
// dibujada con WebGL (raymarching en un shader). Sin librerías externas. Si el navegador no tiene WebGL,
// se queda la cara plana (SVG) de siempre.
(()=>{
const VS=`attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS=`precision highp float;
uniform vec2 R;uniform float T,PAR,BOCA,YAW,PIT,ROL,ESC,BOB;
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1.,0.,0.,0.,c,s,0.,-s,c);}
mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0.,-s,0.,1.,0.,s,0.,c);}
mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0.,-s,c,0.,0.,0.,1.);}
float elip(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-r;}
float cil(vec3 p,float r,float h){vec2 d=abs(vec2(length(p.yz),p.x))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
vec2 mapa(vec3 q){
  vec3 w=q;w.y-=BOB;w/=ESC;
  vec3 a=w-vec3(0.,-.35,0.);a=rz(-.12)*rx(-.22)*ry(-T*.785)*a;
  vec2 m=vec2((length(vec2(length(a.xz)-1.15,a.y))-.016)*ESC,5.);
  vec3 p=ry(-YAW)*rx(-PIT)*rz(-ROL)*w;
  vec2 r=vec2(elip(p,vec3(.9,.83,.855)),1.);
  float v=elip(p-vec3(0.,-.02,.54),vec3(.70,.50,.38));if(v<r.x)r=vec2(v,2.);
  float hy=.13*PAR;
  float o=min(cap(p,vec3(-.27,.06-hy,.9),vec3(-.27,.06+hy,.9),.075),cap(p,vec3(.27,.06-hy,.9),vec3(.27,.06+hy,.9),.075));
  float hb=.12*BOCA;o=min(o,cap(p,vec3(-hb,-.2,.88),vec3(hb,-.2,.88),.035));
  o=min(o,length(p-vec3(0.,1.15,0.))-.085);
  if(o<r.x)r=vec2(o,3.);
  vec3 e=p;e.x=abs(e.x)-.9;float c=cil(e,.2,.07);if(c<r.x)r=vec2(c,4.);
  float s=cap(p,vec3(0.,.8,0.),vec3(0.,1.1,0.),.025);if(s<r.x)r=vec2(s,6.);
  r.x*=ESC;if(m.x<r.x)r=m;return r;}
vec3 nor(vec3 p){vec2 e=vec2(.0015,0.);return normalize(vec3(mapa(p+e.xyy).x-mapa(p-e.xyy).x,mapa(p+e.yxy).x-mapa(p-e.yxy).x,mapa(p+e.yyx).x-mapa(p-e.yyx).x));}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;
  vec3 ro=vec3(0.,.05,4.2),rd=normalize(vec3(uv,-1.75));
  float t=2.6;vec2 h=vec2(1.,0.);
  for(int i=0;i<80;i++){h=mapa(ro+rd*t);if(h.x<.001||t>6.)break;t+=h.x*.9;}
  if(t>6.){gl_FragColor=vec4(0.);return;}
  vec3 p=ro+rd*t,n=nor(p),l=normalize(vec3(.55,.65,.8)),vv=-rd,hv=normalize(l+vv);
  float dif=max(dot(n,l),0.),fr=pow(1.-max(dot(n,vv),0.),3.);
  vec3 col;
  if(h.y==1.){vec3 b=vec3(.93,.38,.08);col=b*(.28+.85*dif)+vec3(1.)*pow(max(dot(n,hv),0.),48.)*.7+vec3(1.,.6,.3)*fr*.55;}
  else if(h.y==2.){col=vec3(.04)*(.4+dif)+vec3(1.)*pow(max(dot(n,hv),0.),90.)*.9+vec3(.9,.5,.2)*fr*.25;}
  else if(h.y==3.||h.y==5.){col=vec3(1.,.8,.5)*(1.1+.3*dif);}
  else if(h.y==4.){col=vec3(.95)*(.35+.7*dif)+vec3(1.)*pow(max(dot(n,hv),0.),30.)*.3;}
  else{col=vec3(.7)*(.3+.8*dif)+vec3(1.)*pow(max(dot(n,hv),0.),60.)*.8;}
  gl_FragColor=vec4(pow(col,vec3(.92)),1.);}`;

const menos=matchMedia('(prefers-reduced-motion: reduce)');
const vistas=[];
function crear(svg){
  const cv=document.createElement('canvas');cv.className=svg.getAttribute('class')+' u3d';cv.setAttribute('aria-hidden','true');
  const gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:false,antialias:true});
  if(!gl)return;
  const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);return gl.getShaderParameter(o,gl.COMPILE_STATUS)?o:null};
  const v=sh(gl.VERTEX_SHADER,VS),f=sh(gl.FRAGMENT_SHADER,FS);if(!v||!f)return;
  const pr=gl.createProgram();gl.attachShader(pr,v);gl.attachShader(pr,f);gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))return;
  gl.useProgram(pr);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const a=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  const U={};['R','T','PAR','BOCA','YAW','PIT','ROL','ESC','BOB'].forEach(k=>U[k]=gl.getUniformLocation(pr,k));
  svg.replaceWith(cv);
  const vista={cv,gl,U,yaw:0,pit:0,rol:0,esc:1,boca:1,arr:{x:0,y:0},sig:4+Math.random()*2};
  // girarla con el mouse o el dedo (solo la del panel, el botón sigue siendo botón)
  if(!cv.closest('button')){let x0=null,y0=0;
    cv.addEventListener('pointerdown',e=>{x0=e.clientX;y0=e.clientY;cv.setPointerCapture(e.pointerId)});
    cv.addEventListener('pointermove',e=>{if(x0===null)return;vista.arr={x:(e.clientX-x0)*.03,y:(e.clientY-y0)*.02}});
    const fin=()=>{x0=null;vista.arr={x:0,y:0}};cv.addEventListener('pointerup',fin);cv.addEventListener('pointercancel',fin);}
  vistas.push(vista);
}
const suave=(a,b,k)=>a+(b-a)*k;
function cuadro(ms){
  const t=menos.matches?0:ms/1000;
  for(const v of vistas){
    const {cv,gl,U}=v;if(!cv.isConnected||!cv.offsetParent)continue;
    const dpr=Math.min(devicePixelRatio||1,2),w=Math.round(cv.clientWidth*dpr),h=Math.round(cv.clientHeight*dpr);
    if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
    const e=cv.closest('[data-e]')?.dataset.e||'lista';
    let yaw=0,pit=0,rol=0,esc=1,boca=1;
    if(e==='lista'){yaw=Math.sin(t*.7)*.25;pit=-.03;rol=Math.sin(t*.7)*.03}
    else if(e==='escucha'){pit=.08;rol=.12;esc=1+.06*Math.abs(Math.sin(t*4.5))}
    else if(e==='piensa'){yaw=Math.sin(t*2)*.35;pit=.2}
    else if(e==='habla'){boca=1+2.4*Math.abs(Math.sin(t*11)*Math.sin(t*4.3+1))}
    const k=menos.matches?1:.12;
    v.yaw=suave(v.yaw,yaw+v.arr.x,k);v.pit=suave(v.pit,pit+v.arr.y,k);v.rol=suave(v.rol,rol,k);v.esc=suave(v.esc,esc,.25);v.boca=suave(v.boca,boca,.5);
    const ciclo=t%v.sig,par=menos.matches?1:(ciclo>v.sig-.16?.15:1);
    gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform2f(U.R,w,h);gl.uniform1f(U.T,t);gl.uniform1f(U.PAR,par);gl.uniform1f(U.BOCA,v.boca);
    gl.uniform1f(U.YAW,v.yaw);gl.uniform1f(U.PIT,v.pit);gl.uniform1f(U.ROL,v.rol);gl.uniform1f(U.ESC,v.esc);gl.uniform1f(U.BOB,menos.matches?0:Math.sin(t*1.96)*.06);
    gl.drawArrays(gl.TRIANGLES,0,3);
  }
  requestAnimationFrame(cuadro);
}
const L=document.getElementById('uma-msgs');
if(L){const g=document.createElement('span');g.className='cara grande';L.before(g)}
document.querySelectorAll('#uma-btn svg.cara, .uma-h svg.cara, .uma span.cara.grande').forEach(crear);
if(vistas.length)requestAnimationFrame(cuadro);
})();
