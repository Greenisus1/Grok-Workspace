#version 330 compatibility

#include "/lib/common.glsl"

in vec2 texCoord;
in vec2 lightCoord;
in vec4 vertexColor;
in vec3 viewPos;
in vec3 worldNormal;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 pixelColor;

void main() {
    vec3 n = normalize(worldNormal);
    vec3 viewDir = normalize(-viewPos);
    float fresnel = pow(1.0 - max(dot(n, viewDir), 0.0), 3.0);
    vec3 water = mix(vec3(0.05, 0.18, 0.22), vec3(0.55, 0.75, 0.82), fresnel);
    vec4 albedo = texture(gtexture, texCoord) * vertexColor;
    vec3 base = mix(albedo.rgb, water, 0.65);
    vec3 lit = lightSurface(base, n, viewPos, lightCoord, 80.0);
    pixelColor = vec4(lit, mix(0.45, 0.85, fresnel));
}
