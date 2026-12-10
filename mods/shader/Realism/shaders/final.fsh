#version 330 compatibility

uniform sampler2D colortex0;
uniform float viewWidth;
uniform float viewHeight;
in vec2 texCoord;

/* RENDERTARGETS: 0 */
layout(location = 0) out vec4 pixelColor;

vec3 aces(vec3 x) {
    const float a = 2.51;
    const float b = 0.03;
    const float c = 2.43;
    const float d = 0.59;
    const float e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

void main() {
    vec3 color = texture(colortex0, texCoord).rgb;
    vec2 texel = 2.5 / vec2(viewWidth, viewHeight);
    vec3 bloom = vec3(0.0);
    float weight = 0.0;
    for (int x = -3; x <= 3; x++) {
        for (int y = -3; y <= 3; y++) {
            vec3 sampleColor = texture(colortex0, texCoord + vec2(x, y) * texel).rgb;
            float bright = max(max(sampleColor.r, sampleColor.g), sampleColor.b);
            float w = exp(-float(x * x + y * y) * 0.18) * smoothstep(0.55, 1.3, bright);
            bloom += sampleColor * w;
            weight += w;
        }
    }
    if (weight > 0.001) bloom /= weight;
    color += bloom * 0.45;
    color *= vec3(1.04, 1.0, 0.96);
    color = aces(color);
    pixelColor = vec4(color, 1.0);
}
