#version 330 compatibility

#include "/lib/common.glsl"
#include "/lib/waves.glsl"

uniform float frameTimeCounter;
uniform mat4 gbufferModelView;

in vec2 texCoord;
in vec2 lightCoord;
in vec4 vertexColor;
in vec3 viewPos;
in vec3 worldNormal;
in vec3 worldPos;
in float surface;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 pixelColor;

void main() {
    vec4 albedo = texture(gtexture, texCoord) * vertexColor;
    float heat = albedo.r - max(albedo.g, albedo.b);
    if (heat > 0.18 && albedo.r > 0.3) {
        float pulse = 0.85 + 0.15 * sin(worldPos.x * 4.0 + worldPos.z * 3.0 + frameTimeCounter * 2.2);
        vec3 glow = albedo.rgb * (1.7 * pulse);
        pixelColor = vec4(glow, 0.95);
        return;
    }

    vec3 n = normalize(worldNormal);
    if (surface > 0.5) {
        float e = 0.04;
        float h = realismWave(worldPos, frameTimeCounter);
        float hx = realismWave(worldPos + vec3(e, 0.0, 0.0), frameTimeCounter);
        float hz = realismWave(worldPos + vec3(0.0, 0.0, e), frameTimeCounter);
        vec3 worldWave = normalize(vec3(h - hx, e, h - hz));
        n = normalize(mat3(gbufferModelView) * worldWave);
    }

    vec3 viewDir = normalize(-viewPos);
    float fresnel = pow(1.0 - max(dot(normalize(n), viewDir), 0.0), 4.0);
    vec3 deep = vec3(0.02, 0.10, 0.13);
    vec3 shallow = vec3(0.20, 0.48, 0.46);
    vec3 water = mix(deep, shallow, 0.35 + fresnel * 0.4);
    water = mix(water, albedo.rgb, 0.25);
    vec3 lit = lightSurface(water, n, viewPos, lightCoord, 96.0);
    vec3 sun = sunDirection();
    vec3 halfDir = normalize(sun + viewDir);
    float facing = max(dot(normalize(n), halfDir), 0.0);
    float glint = pow(facing, 280.0);
    float sheen = pow(facing, 24.0);
    lit += (glint * 1.6 + sheen * 0.18) * vec3(1.0, 0.96, 0.82);
    lit = mix(lit, vec3(0.78, 0.88, 0.94), fresnel * 0.55);
    pixelColor = vec4(lit, mix(0.62, 0.92, fresnel));
}
