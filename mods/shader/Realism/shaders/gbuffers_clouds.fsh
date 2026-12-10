#version 330 compatibility

uniform float viewHeight;
in vec4 vertexColor;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 pixelColor;

void main() {
    float h = clamp(gl_FragCoord.y / viewHeight, 0.0, 1.0);
    vec3 horizon = vec3(0.72, 0.78, 0.82);
    vec3 zenith = vec3(0.28, 0.48, 0.78);
    vec3 sky = mix(horizon, zenith, smoothstep(0.0, 0.7, h));
    pixelColor = vec4(sky * vertexColor.rgb, 1.0);
}
