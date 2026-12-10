#version 330 compatibility

uniform sampler2D tex;

in vec2 texCoord;
in vec4 vertexColor;

void main() {
    vec4 albedo = texture(tex, texCoord) * vertexColor;
    if (albedo.a < 0.1) discard;
    gl_FragData[0] = vec4(albedo.rgb, 1.0);
}
