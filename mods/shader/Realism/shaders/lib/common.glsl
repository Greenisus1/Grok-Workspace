#ifndef REALISM_COMMON
#define REALISM_COMMON

uniform sampler2D gtexture;
uniform sampler2D lightmap;
uniform sampler2D shadowtex0;
uniform mat4 gbufferModelViewInverse;
uniform mat4 shadowModelView;
uniform mat4 shadowProjection;
uniform vec3 shadowLightPosition;

const int shadowMapResolution = 4096;
const float shadowSoftness = 2.2;
const float sunStrength = 1.25;

vec3 sunDirection() {
    vec3 sun = shadowLightPosition;
    if (dot(sun, sun) < 0.0001) sun = vec3(0.45, 0.75, 0.28);
    return normalize(sun);
}

float shadowSample(vec3 viewPos, vec3 normal) {
    vec3 n = normalize(normal);
    vec3 sun = sunDirection();
    vec3 offset = viewPos + n * 0.08;
    vec4 world = gbufferModelViewInverse * vec4(offset, 1.0);
    vec4 shadowClip = shadowProjection * shadowModelView * world;
    if (shadowClip.w <= 0.0) return 1.0;
    vec3 coord = shadowClip.xyz / shadowClip.w * 0.5 + 0.5;
    if (coord.x < 0.0 || coord.x > 1.0 || coord.y < 0.0 || coord.y > 1.0 || coord.z < 0.0 || coord.z > 1.0) return 1.0;
    float slope = 1.0 - clamp(dot(n, sun), 0.0, 1.0);
    float bias = 0.00045 + slope * 0.0018;
    float occluded = 0.0;
    vec2 texel = shadowSoftness / float(shadowMapResolution);
    for (int x = -2; x <= 2; x++) {
        for (int y = -2; y <= 2; y++) {
            float closest = texture(shadowtex0, coord.xy + vec2(x, y) * texel).r;
            occluded += (coord.z - bias > closest) ? 1.0 : 0.0;
        }
    }
    return 1.0 - occluded / 25.0;
}

vec3 lightSurface(vec3 albedo, vec3 normal, vec3 viewPos, vec2 lightCoord, float specPower) {
    vec3 n = normalize(normal);
    vec3 sun = sunDirection();
    float day = clamp(sun.y * 1.6, 0.05, 1.0);
    float ndotl = max(dot(n, sun), 0.0);
    float shadow = shadowSample(viewPos, n);
    float sunVis = shadow * ndotl;
    vec3 sky = vec3(0.62, 0.74, 0.88);
    vec3 bounce = vec3(0.46, 0.38, 0.28);
    vec3 ambient = sky * (0.16 + 0.12 * n.y) + bounce * (0.10 + 0.10 * max(-n.y, 0.0));
    float skyVis = mix(0.34, 1.0, shadow);
    vec4 blockLight = texture(lightmap, lightCoord);
    vec3 sunColor = vec3(1.0, 0.92, 0.74) * sunStrength;
    vec3 lit = albedo * (ambient * skyVis + sunColor * sunVis * day);
    lit *= mix(vec3(0.72), blockLight.rgb, 0.55);
    vec3 viewDir = normalize(-viewPos);
    vec3 halfDir = normalize(sun + viewDir);
    float spec = pow(max(dot(n, halfDir), 0.0), specPower) * sunVis * day;
    lit += spec * sunColor * mix(0.12, 0.7, specPower / 80.0);
    return lit;
}

#endif
