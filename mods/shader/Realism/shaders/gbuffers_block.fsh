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
    vec4 albedo = texture(gtexture, texCoord) * vertexColor;
    if (albedo.a < 0.1) discard;
    float shine = clamp(dot(albedo.rgb, vec3(0.3, 0.4, 0.3)) - 0.35, 0.0, 1.0);
    vec3 lit = lightSurface(albedo.rgb, worldNormal, viewPos, lightCoord, mix(24.0, 64.0, shine));
    pixelColor = vec4(lit, albedo.a);
}
