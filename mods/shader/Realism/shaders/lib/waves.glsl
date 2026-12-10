float realismWave(vec3 world, float time) {
    vec2 p = world.xz;
    float swell = sin(dot(p, vec2(0.85, 1.15)) + time * 1.3) * 0.08
        + sin(dot(p, vec2(-1.25, 0.45)) - time * 1.05) * 0.05
        + sin(dot(p, vec2(0.35, -0.70)) + time * 0.8) * 0.035;
    float ripple = sin(dot(p, vec2(3.2, 2.4)) - time * 2.4) * 0.016
        + sin(dot(p, vec2(-2.1, 4.6)) + time * 2.8) * 0.012
        + sin(dot(p, vec2(5.4, -1.3)) + time * 3.2) * 0.008;
    return swell + ripple;
}
