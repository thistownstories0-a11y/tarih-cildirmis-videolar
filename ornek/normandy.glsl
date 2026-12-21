void deform(inout vec3 P,inout vec3 N){}

float roadX(float z){return 9.+2.2*sin(z*.045)+1.2*sin(z*.13);}

void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    float lit=.42+.62*nl;
    if(k==20){
        // patchwork Normandy fields: greens and wheat, separated by darker hedge lines
        vec2 cell=floor(P.xz/26.+vec2(.3,.7));
        float h=fract(sin(dot(cell,vec2(12.9898,78.233)))*43758.5453);
        vec3 grass=mix(vec3(.20,.42,.15),vec3(.38,.58,.2),h);
        vec3 wheat=vec3(.74,.62,.28);
        vec3 base=h>.78?wheat:grass;
        base*=.86+.28*noise(P.xz*.09);
        base+=.05*sin(P.x*2.1+P.z*.7)*(h>.78?1.:0.);
        // dirt road
        float d=abs(P.x-roadX(P.z));
        base=mix(base,vec3(.47,.37,.25)*(.9+.2*noise(P.xz*.7)),1.-smoothstep(1.6,2.3,d));
        base=mix(base,vec3(.36,.28,.19),(1.-smoothstep(.12,.3,abs(d-.9)))*(1.-smoothstep(1.6,2.3,d)));
        // fake tank tracks pressed by the bulldozer in the night camp (z<-60)
        if(P.z<-58.&&P.z>-125.){
            float lane=mod(P.x+3.,9.)-4.5;
            float tr=(1.-smoothstep(.18,.32,abs(abs(lane)-1.1)))*smoothstep(-58.,-64.,P.z);
            base=mix(base,vec3(.26,.2,.13),.75*tr*step(abs(P.x),40.));
        }
        col=base*lit;
    }
    if(k==21){ // far hills: soft blue-green
        col=mix(vec3(.18,.32,.24),vec3(.45,.55,.62),.35+.3*noise(P.xz*.02))*(.55+.5*nl);
    }
    if(k==60){ // olive-drab rubber with a soft sheen (inflatable)
        col=vec3(.25,.30,.13)*(.45+.7*nl)+.10*pow(sat(nl),6.)+.05*grit;
    }
    if(k==61)col=vec3(.86,.62,.12)*(.45+.65*nl);      // bulldozer yellow
    if(k==62)col=vec3(.42,.45,.48)*(.45+.65*nl);      // plane grey
    if(k==63)col=vec3(.16,.16,.15)*(.5+.5*nl);        // tyres, steel
    if(k==64)col=vec3(.93,.92,.86)*(.55+.5*nl);       // white star / canvas
    if(k==66)col=vec3(.2,.24,.12)*(.4+.5*nl);         // dark olive (real tanks)
}
