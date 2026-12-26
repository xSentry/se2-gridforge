"""GridForge studio lighting for the SDK preview. No engine shaders."""

VERTEX = """
#version 330
in vec3 vertex, normal, origin, paint;
in vec2 uv;
in mat3 rotation;
uniform mat4 camera;
uniform vec2 armorPeriod;
out vec3 world, nrm, tint;
out vec2 tex;
void main() {
    world = rotation * vertex + origin;
    nrm = rotation * normal;
    tint = paint;
    tex = uv;
    if (armorPeriod.x>0.) {
        vec3 n = normalize(nrm);
        vec3 across = normalize(cross(abs(n.y)>.99 ? vec3(0,0,1) : vec3(0,1,0),n));
        tex = vec2(dot(world,across),dot(world,cross(n,across)))/armorPeriod;
    }
    gl_Position = camera * vec4(world,1);
}
"""

DEPTH = """
#version 330
void main() {}
"""

SURFACE = """
#version 330
in vec3 world, nrm, tint;
in vec2 tex;
uniform sampler2D cm, nr, extra;
uniform sampler2DShadow shadows;
uniform mat4 lightCamera;
uniform vec3 light, eye;
uniform bool glass, decal, perspective;
uniform vec4 lamp[32], beam[32];
uniform int lightCount;
uniform int lens;
uniform int finish;
uniform float fresnel;
out vec4 color;

float visibility(vec3 normal) {
    vec3 q = (lightCamera * vec4(world,1)).xyz * .5 + .5;
    q.z -= .00006 + .00015 * (1.-abs(dot(normal, light)));
    float sum = 0.;
    for (int i=-1;i<=1;i++) for (int j=-1;j<=1;j++)
        sum += texture(shadows,q+vec3(i,j,0)/2048.);
    return sum/9.;
}

void main() {
    if (tint.r < 0.) {
        color=vec4(1.,0.,.85,1.);
        return;
    }
    if (finish==2) {
        color=vec4(.9,.93,.96,1.);
        return;
    }
    vec3 view = normalize(perspective ? eye-world : eye);
    vec3 normal = normalize(nrm);
    if (finish==1) {
        if (dot(normal,view)<0.) normal=-normal;
        float diffuse = max(dot(normal,light),0.)*visibility(normal);
        float fill = .38+.13*normal.y+.07*max(dot(normal,view),0.);
        color = vec4(vec3(fill+.42*diffuse),1.);
        return;
    }
    vec4 base = texture(cm,tex);
    vec4 detail = texture(nr,tex);
    vec4 mask = texture(extra,tex);
    // Build the tangent frame from the actual UV chart, including mirrored islands.
    vec3 a = cross(dFdy(world),normal), b = cross(normal,dFdx(world));
    vec3 t = a*dFdx(tex.x) + b*dFdy(tex.x);
    vec3 u = a*dFdx(tex.y) + b*dFdy(tex.y);
    vec3 local = detail.xyz*2.-1.;
    float f = inversesqrt(max(1e-16,max(dot(t,t),dot(u,u))));
    vec3 n = normalize(normal*local.z + f*(local.x*t-local.y*u));
    if (dot(normal,view)<0.) n=-n;
    if (decal && mask.a<.45) discard;
    float rough = clamp(detail.a,.14,.95);
    float metal = base.a;
    vec3 albedo = base.rgb * mix(vec3(1),tint*1.85,mask.b);
    albedo = pow(max(albedo,vec3(.001)),vec3(2.2));
    float ndv = clamp(dot(n,view),0.,1.);
    float rim = pow(1.-ndv,4.);
    vec3 r = reflect(-view,n);
    vec3 sky = mix(vec3(.12,.15,.22),vec3(.64,.77,1.),.5+.5*r.y);
    float strip = smoothstep(.86-rough*.3,.94,abs(r.x*.78+r.z*.62));
    vec3 reflected = sky + strip*vec3(1.3,1.42,1.6)*(1.-rough);
    float sun = visibility(normal);
    float spec = pow(max(dot(r,light),0.),mix(140.,5.,rough*rough));
    vec3 brdf = mix(vec3(.045),albedo,metal);
    vec3 fill = vec3(.22,.27,.39) * (.85+.45*n.y);
    vec3 direct = vec3(2.,1.83,1.55) * max(dot(n,light),0.) * sun;
    vec3 localLight = vec3(0);
    for (int i=0; i<lightCount; ++i) {
        vec3 delta = lamp[i].xyz-world;
        float d2 = max(dot(delta,delta),.0001);
        vec3 dir = delta*inversesqrt(d2);
        float cone = beam[i].w < 0. ? 1. :
            smoothstep(beam[i].w-.06,beam[i].w,dot(-dir,beam[i].xyz));
        float attenuation = lamp[i].w*cone/(.4+d2);
        direct += vec3(1.,.92,.8)*attenuation*max(dot(n,dir),0.)*4.;
        localLight += vec3(1.,.92,.8)*attenuation*pow(max(dot(r,dir),0.),40.);
    }
    vec3 rgb = albedo*(1.-metal*.65)*(fill+direct)*mask.r;
    rgb += (brdf+rim*.28)*(reflected*mask.r*(1.-.6*rough)+5.*sun*spec);
    if (lens==0) rgb += mask.g*albedo*2.;
    if (lens>0) rgb += vec3(2.4,2.25,2.)*max(.3,mask.r);
    rgb += localLight;
    float thickness = 1.;
    if (glass) {
        float edge = pow(1.-ndv,clamp(3.+fresnel,2.,8.));
        thickness = (.32+.18*rough+edge*1.35)*(.75+.25*mask.a);
        rgb = mix(vec3(.012,.036,.065),base.rgb*.2,.2)+
            reflected*(.085+edge*.6)+spec*sun+localLight;
    }
    color = vec4(pow(rgb/(.88+rgb*.55),vec3(1./2.2))*thickness,thickness);
}
"""

QUAD = """
#version 330
out vec2 uv;
void main() {
    uv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    gl_Position = vec4(uv*2.-1.,0,1);
}
"""

CONTACT = """
#version 330
uniform sampler2D depth, picture, panes;
uniform mat4 inverseCamera;
in vec2 uv;
out vec4 color;
vec3 point(vec2 q){
    vec4 p=inverseCamera*vec4(vec3(q,texture(depth,q).r)*2.-1.,1.);
    return p.xyz/p.w;
}
void main(){
    vec3 p=point(uv);
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    color=texture(picture,uv);
    vec4 glass=texture(panes,uv);
    if (glass.a>0.) color.rgb=mix(glass.rgb/glass.a,color.rgb,exp(-glass.a));
    if (texture(depth,uv).r>=1.) return;
    vec2 pixel=1./vec2(textureSize(depth,0));
    float amount=0.;
    for (int i=1;i<=28;i++) {
        float a=float(i)*2.39996;
        vec2 q=uv+vec2(cos(a),sin(a))*pixel*(1.5+float(i*i)*.044);
        vec3 v=point(q)-p;
        float d=max(.00001,length(v));
        amount+=max(0.,dot(n,v)/d-.07)*smoothstep(.0,.015,d)*(1.-smoothstep(.12,1.25,d));
    }
    color.rgb*=max(.42,1.-amount*.064);
}
"""
