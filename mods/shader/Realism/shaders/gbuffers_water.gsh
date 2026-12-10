#version 330 compatibility

layout(triangles) in;
layout(triangle_strip, max_vertices = 256) out;

uniform mat4 gbufferModelView;
uniform mat4 gbufferModelViewInverse;
uniform vec3 cameraPosition;
uniform float frameTimeCounter;

in vec2 vTexCoord[];
in vec2 vLightCoord[];
in vec4 vVertexColor[];
in vec3 vViewPos[];
in vec3 vViewNormal[];
in vec3 vWorldPos[];

out vec2 texCoord;
out vec2 lightCoord;
out vec4 vertexColor;
out vec3 viewPos;
out vec3 worldNormal;
out vec3 worldPos;
out float surface;

#include "/lib/waves.glsl"

void emitAt(float u, float v) {
    float w = 1.0 - u - v;
    vec3 view = vViewPos[0] * w + vViewPos[1] * u + vViewPos[2] * v;
    vec3 normal = normalize(vViewNormal[0] * w + vViewNormal[1] * u + vViewNormal[2] * v);
    vec3 world = vWorldPos[0] * w + vWorldPos[1] * u + vWorldPos[2] * v;
    vec3 worldNormalFlat = mat3(gbufferModelViewInverse) * normal;
    float top = worldNormalFlat.y > 0.65 ? 1.0 : 0.0;
    if (top > 0.5) {
        world.y += realismWave(world, frameTimeCounter);
        view = (gbufferModelView * vec4(world - cameraPosition, 1.0)).xyz;
    }
    gl_Position = gl_ProjectionMatrix * vec4(view, 1.0);
    texCoord = vTexCoord[0] * w + vTexCoord[1] * u + vTexCoord[2] * v;
    lightCoord = vLightCoord[0] * w + vLightCoord[1] * u + vLightCoord[2] * v;
    vertexColor = vVertexColor[0] * w + vVertexColor[1] * u + vVertexColor[2] * v;
    viewPos = view;
    worldNormal = normal;
    worldPos = world;
    surface = top;
    EmitVertex();
}

void main() {
    const int n = 8;
    float stepSize = 1.0 / float(n);
    for (int row = 0; row < n; row++) {
        for (int col = 0; col < n - row; col++) {
            float u = float(col) * stepSize;
            float v = float(row) * stepSize;
            emitAt(u, v);
            emitAt(u + stepSize, v);
            emitAt(u, v + stepSize);
            EndPrimitive();
            if (col + row < n - 1) {
                emitAt(u + stepSize, v);
                emitAt(u + stepSize, v + stepSize);
                emitAt(u, v + stepSize);
                EndPrimitive();
            }
        }
    }
}
