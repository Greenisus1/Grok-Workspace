#ifndef REALISM_COMMON
#define REALISM_COMMON

uniform sampler2D gtexture;
uniform sampler2D lightmap;
uniform sampler2D shadowtex0;
uniform mat4 gbufferModelViewInverse;
uniform mat4 shadowModelView;
uniform mat4 shadowProjection;
uniform float viewWidth;
uniform float viewHeight;
uniform vec3 shadowLightPosition;

const float shadowSoftness = 1.5;
const float sunStrength = 1.15;

vec3 sunDirection(vec3 normalFallback) {
    vec3 sun = normalize(shadowLightPosition);
    if (length(shadowLightPosition) < 0.001) sun = normalize(vec3(0.35, 0.85, 0.25));
    return sun;
}

float shadowSample(vec3 viewPos, vec3 normal) {
    vec4 world = gbufferModelViewInverse * vec4(viewPos, 1.0);
    vec4 shadowClip = shadowProjection * shadowModelView * world;
    vec3 ndc = shadowClip.xyz / shadowClip.w;
    vec3 coord = ndc * 0.5 + 0.5;
    if (coord.x < 0.0 || coord.x > 1.0 || coord.y < 0.0 || coord.y > 1.0) return 1.0;
    float bias = max(0.002 * (1.0 - dot(normalize(normal), sunDirection(normal))), 0.0006);
    float occluded = 0.0;
    vec2 texel = shadowSoftness / vec2(4096.0);
    for (int x = -1; x <= 1; x++) {
        for (int y = -1; y <= 1; y++) {
            float closest = texture(shadowtex0, coord.xy + vec2(x, y) * texel).r;
            occluded += coord.z - bias > closest ? 1.0 : 0.0;
        }
    }
    return 1.0 - occluded / 9.0;
}

vec3 lightSurface(vec3 albedo, vec3 normal, vec3 viewPos, vec2 lightCoord, float specPower) {
    vec3 n = normalize(normal);
    vec3 sun = sunDirection(n);
    float day = clamp(sun.y * 1.4, 0.08, 1.0);
    float ndotl = max(dot(n, sun), 0.0);
    float shadow = shadowSample(viewPos, n);
    vec3 sky = vec3(0.55, 0.68, 0.82);
    vec3 bounce = vec3(0.42, 0.36, 0.28);
    vec3 ambient = sky * (0.22 + 0.18 * n.y) + bounce * (0.16 + 0.12 * max(-n.y, 0.0));
    vec4 blockLight = texture(lightmap, lightCoord);
    vec3 sunColor = vec3(1.0, 0.93, 0.78) * sunStrength;
    vec3 lit = albedo * (ambient + sunColor * ndotl * shadow * day);
    lit *= mix(vec3(1.0), blockLight.rgb, 0.35);
    vec3 viewDir = normalize(-viewPos);
    vec3 halfDir = normalize(sun + viewDir);
    float spec = pow(max(dot(n, halfDir), 0.0), specPower) * ndotl * shadow * day;
    lit += spec * sunColor * mix(0.15, 0.85, specPower / 64.0);
    return lit;
}

#endif
