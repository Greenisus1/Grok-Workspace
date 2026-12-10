#version 330 compatibility

uniform mat4 gbufferModelViewInverse;
uniform vec3 cameraPosition;

out vec2 vTexCoord;
out vec2 vLightCoord;
out vec4 vVertexColor;
out vec3 vViewPos;
out vec3 vViewNormal;
out vec3 vWorldPos;

void main() {
    vec4 view = gl_ModelViewMatrix * gl_Vertex;
    gl_Position = gl_ProjectionMatrix * view;
    vViewPos = view.xyz;
    vTexCoord = gl_MultiTexCoord0.xy;
    vLightCoord = (gl_TextureMatrix[1] * gl_MultiTexCoord1).xy;
    vVertexColor = gl_Color;
    vViewNormal = gl_NormalMatrix * gl_Normal;
    vWorldPos = (gbufferModelViewInverse * view).xyz + cameraPosition;
}
