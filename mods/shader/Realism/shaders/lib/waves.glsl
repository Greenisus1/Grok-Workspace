float realismWave(vec3 world, float time) {
    return sin(world.x * 1.7 + time * 1.6) * 0.07
        + sin(world.z * 1.3 - time * 1.3) * 0.06
        + sin((world.x + world.z) * 0.55 + time * 0.9) * 0.05;
}
