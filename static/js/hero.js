/* The logo mark as a lacquered 3D object, ray marched in a small WebGL shader.
   The static SVG underneath stays visible whenever WebGL is missing or slow. */
(function () {
  var canvas = document.querySelector('[data-hero]');
  if (!canvas) return;
  var stage = canvas.parentElement;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  var VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var FRAG = [
    'precision highp float;',
    'uniform vec2 R;uniform float T,A,S;uniform vec2 M;',
    'mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}',
    'float box2(vec2 p,vec2 c,vec2 h){vec2 d=abs(p-c)-h;return length(max(d,0.))+min(max(d.x,d.y),0.);}',
    'float slab(float d,float z,float h){vec2 w=vec2(d+.04,abs(z)-h+.04);return min(max(w.x,w.y),0.)+length(max(w,0.))-.04;}',
    'float cube(vec3 p,float s){vec3 d=abs(p)-s;return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.)-.012;}',
    /* returns distance and material id */
    'vec2 map(vec3 p){',
    ' float k=1.-A;',
    ' vec3 q=p-vec3(k*.9,-k*.7,-k*.6);q.xy=rot(k*.9)*q.xy;',
    ' float l=min(box2(q.xy,vec2(.6437,0.),vec2(.3563,1.)),box2(q.xy,vec2(0.,-.6412),vec2(1.,.3588)));',
    ' l=max(l,(q.x-q.y-1.2864)*.7071);',
    ' vec2 res=vec2(slab(l,q.z,.2),0.);',
    ' vec3 s=p-vec3(-.6247,.628,0.)-vec3(-k*1.5,k*1.1,k*1.4);',
    ' s.z-=sin(T*.9)*.13*A;s.xz=rot(k*3.+sin(T*.55)*.16)*s.xz;s.yz=rot(k*2.)*s.yz;',
    ' float b=slab(box2(s.xy,vec2(0.),vec2(.3753,.372)),s.z,.2);',
    ' if(b<res.x)res=vec2(b,1.);',
    ' for(int i=0;i<3;i++){',
    '  float f=float(i);float a=T*(.22+f*.07)+f*2.3;',
    '  vec3 c=vec3(cos(a)*(1.45+f*.1),sin(a*.7+f)*1.05,sin(a)*.75);',
    '  vec3 u=p-c*(1.+k);u.xy=rot(a*1.7)*u.xy;u.xz=rot(a)*u.xz;',
    '  float d=cube(u,.045+f*.018);if(d<res.x)res=vec2(d,2.+f);',
    ' }',
    ' return res;',
    '}',
    'vec3 normal(vec3 p){vec2 e=vec2(1.,-1.)*.0025;return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}',
    'float strip(vec3 r,vec3 d,float w){return smoothstep(1.-w,1.-w*.35,dot(r,normalize(d)));}',
    'vec3 env(vec3 r){',
    ' vec3 c=mix(vec3(.015,.012,.018),vec3(.2,.17,.2),smoothstep(-.5,.9,r.y));',
    ' c+=vec3(1.)*strip(r,vec3(-.55,.65,.52),.09)*1.15;',
    ' c+=vec3(1.,.93,.95)*smoothstep(.07,.0,abs(r.x-.62+r.y*.25))*smoothstep(-.2,.5,r.z)*.75;',
    ' c+=vec3(1.,.15,.42)*strip(r,vec3(.8,-.45,-.2),.45)*.9;',
    ' c+=vec3(.35,.45,1.)*strip(r,vec3(-.9,-.2,-.35),.2)*.35;',
    ' return c;',
    '}',
    'void main(){',
    ' vec2 uv=(2.*gl_FragCoord.xy-R)/min(R.x,R.y);',
    ' float focal=3.05;float px=2./(min(R.x,R.y)*focal);',
    ' vec3 ro=vec3(0.,0.,4.9),rd=normalize(vec3(uv,-focal));',
    ' float ry=-.42+M.x*.55+sin(T*.33)*.22+S*1.6;float rx=.16+M.y*.32+sin(T*.27)*.07;',
    ' ro.yz=rot(rx)*ro.yz;rd.yz=rot(rx)*rd.yz;ro.xz=rot(ry)*ro.xz;rd.xz=rot(ry)*rd.xz;',
    ' float rad=mix(3.6,2.05,A);float bb=dot(ro,rd),cc=dot(ro,ro)-rad*rad,h=bb*bb-cc;',
    ' if(h<0.){gl_FragColor=vec4(0.);return;}',
    ' h=sqrt(h);float t=-bb-h,end=-bb+h;float near=1e3,nt=t;vec2 m=vec2(1.,0.);bool hit=false;',
    ' for(int i=0;i<80;i++){',
    '  m=map(ro+rd*t);float cov=m.x/(t*px);',
    '  if(cov<near){near=cov;nt=t;}',
    '  if(m.x<t*px*.35){hit=true;nt=t;break;}',
    '  t+=m.x*.92;if(t>end)break;',
    ' }',
    ' float alpha=hit?1.:1.-smoothstep(.25,1.5,near);',
    ' if(alpha<=0.){gl_FragColor=vec4(0.);return;}',
    ' vec3 p=ro+rd*nt;vec3 n=normal(p);float id=map(p).y;vec3 r=normalize(reflect(rd,n)+p*.22);',
    ' vec3 base=id<1.5?vec3(.8,.045,.29):(id<2.5?vec3(.93):(id<3.5?vec3(.8,.045,.29):vec3(.1,.1,.12)));',
    ' float dif=max(dot(n,normalize(vec3(-.45,.7,.55))),0.);',
    ' float fill=max(dot(n,normalize(vec3(.7,.1,.7))),0.);',
    ' float fr=pow(1.-max(dot(n,-rd),0.),3.);',
    ' vec3 col=base*(.2+dif*.78+fill*.24);',
    ' col+=env(r)*(.16+fr*.9);',
    ' col+=pow(max(dot(r,normalize(vec3(-.45,.7,.55))),0.),48.)*.55;',
    /* soft gradient across each face, then single bytes lighting up in a slow sweep */
    ' float face=step(id,1.5);',
    ' col*=mix(1.,.55+.75*smoothstep(-1.3,1.3,p.y*.8-p.x*.45),face);',
    ' float sheen=smoothstep(.42,0.,abs(p.x*.75+p.y*.65-sin(T*.35+M.x*2.)*1.5));',
    ' col+=sheen*sheen*vec3(1.,.5,.66)*.3*face;',
    ' vec2 cell=floor(p.xy*8.);vec2 g=abs(fract(p.xy*8.)-.5);',
    ' float rnd=fract(sin(dot(cell,vec2(12.9898,78.233)))*43758.5453);',
    ' float bit=step(max(g.x,g.y),.4)*step(.9,abs(n.z))*step(.78,rnd);',
    ' float pulse=pow(max(0.,sin(T*1.15+rnd*30.)),10.);',
    ' col+=bit*pulse*vec3(1.,.62,.75)*.34*face;',
    ' col=col/(1.+col*.16)*1.08;',
    ' gl_FragColor=vec4(col*alpha,alpha);',
    '}'
  ].join('\n');

  var gl, uniforms = {}, scale = 1, raf = 0, visible = true;
  var start = 0, mx = 0, my = 0, tx = 0, ty = 0, slow = 0, frames = 0, before = 0;

  function shader(type, source) {
    var s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    gl.attachShader(this, s);
  }

  function init() {
    gl = canvas.getContext('webgl', { antialias: false, powerPreference: 'high-performance', failIfMajorPerformanceCaveat: true });
    if (!gl) return;
    var program = gl.createProgram();
    shader.call(program, gl.VERTEX_SHADER, VERT);
    shader.call(program, gl.FRAGMENT_SHADER, FRAG);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return;
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    ['R', 'T', 'A', 'S', 'M'].forEach(function (name) { uniforms[name] = gl.getUniformLocation(program, name); });
    resize();
    stage.classList.add('live');
    run();
  }

  function resize() {
    var ratio = Math.min(devicePixelRatio || 1, 1.5) * scale;
    canvas.width = Math.max(1, Math.round(canvas.clientWidth * ratio));
    canvas.height = Math.max(1, Math.round(canvas.clientHeight * ratio));
    gl.viewport(0, 0, canvas.width, canvas.height);
  }

  function draw(now) {
    raf = 0;
    if (!start) start = now + (document.documentElement.classList.contains('intro') ? 950 : 0);
    var t = Math.max(0, now - start) / 1000;
    var a = still ? 1 : 1 - Math.pow(2, -5 * Math.min(t / 1.8, 1)) * (1 - Math.min(t / 1.8, 1));
    mx += (tx - mx) * 0.05;
    my += (ty - my) * 0.05;
    gl.uniform2f(uniforms.R, canvas.width, canvas.height);
    gl.uniform1f(uniforms.T, still ? 1.4 : t);
    gl.uniform1f(uniforms.A, a);
    gl.uniform1f(uniforms.S, still ? 0 : Math.min(scrollY / innerHeight, 1.2));
    gl.uniform2f(uniforms.M, mx, my);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    /* Lower the resolution if the device cannot keep up */
    if (before && now - before < 250) { slow += now - before; frames++; }
    before = now;
    if (frames === 40) {
      if (slow / frames > 24 && scale > 0.45) { scale *= 0.78; resize(); }
      slow = frames = 0;
    }
    if (!still) run();
  }

  function run() {
    if (!raf && visible && !document.hidden) raf = requestAnimationFrame(draw);
  }

  addEventListener('pointermove', function (e) {
    tx = (e.clientX / innerWidth - 0.5) * -1.2;
    ty = (e.clientY / innerHeight - 0.5) * 0.9;
  }, { passive: true });
  addEventListener('resize', function () { if (gl) { resize(); run(); } });
  document.addEventListener('visibilitychange', function () { if (gl) run(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (gl) run();
    }).observe(stage);
  }
  canvas.addEventListener('webglcontextlost', function () {
    visible = false;
    stage.classList.remove('live');
  });

  if ('requestIdleCallback' in window) requestIdleCallback(init, { timeout: 600 });
  else setTimeout(init, 120);
})();
