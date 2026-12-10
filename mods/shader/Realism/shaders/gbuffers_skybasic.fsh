#version 330 compatibility

uniform float viewWidth;
uniform float viewHeight;
uniform vec3 shadowLightPosition;
in vec4 vertexColor;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 pixelColor;

void main() {
    vec2 uv = gl_FragCoord.xy / vec2(viewWidth, viewHeight);
    float h = uv.y;
    vec3 horizon = vec3(0.86, 0.72, 0.55);
    vec3 zenith = vec3(0.16, 0.34, 0.72);
    vec3 sky = mix(horizon, zenith, smoothstep(0.05, 0.75, h));
    vec2 sunUv = vec2(0.72, 0.62);
    if (shadowLightPosition.y < 0.0) sunUv = vec2(0.5, 0.18);
    float sunDist = distance(uv, sunUv);
    sky += vec3(1.0, 0.85, 0.55) * exp(-sunDist * 18.0) * 1.6;
    sky += vec3(1.0, 0.9, 0.7) * exp(-sunDist * 90.0);
    pixelColor = vec4(sky * vertexColor.rgb, 1.0);
}
