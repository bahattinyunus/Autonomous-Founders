"""Playwright + Chrome WebGL2 ile 3B raymarched sahneleri yüksek çözünürlüklü PNG olarak render eder.

Üretilen dosyalar:
  - assets/banner.png
  - assets/edge-sentinel.png
  - assets/siber-akinci.png
  - assets/q-optimize.png
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ASSETS = Path(__file__).resolve().parent.parent / "assets"

COMMON_GLSL = r"""#version 300 es
precision highp float;
out vec4 fragColor;
uniform vec2 u_res;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

mat2 rot(float a) {
    float c = cos(a), s = sin(a);
    return mat2(c, -s, s, c);
}

float sdBox(vec3 p, vec3 b) {
    vec3 q = abs(p) - b;
    return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0);
}

float sdRoundBox(vec3 p, vec3 b, float r) {
    vec3 q = abs(p) - b;
    return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - r;
}

float sdCapsule(vec3 p, vec3 a, vec3 b, float r) {
    vec3 pa = p - a, ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h) - r;
}

float sdTorus(vec3 p, vec2 t) {
    vec2 q = vec2(length(p.xz) - t.x, p.y);
    return length(q) - t.y;
}

vec3 aces(vec3 x) {
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}
"""

BANNER_FRAG = COMMON_GLSL + r"""
vec2 mapScene(vec3 p) {
    // Floor
    float dFloor = p.y;
    vec2 res = vec2(dFloor, 1.0);

    // Repeating industrial server/edge monoliths along left & right flanks
    vec3 q = p;
    q.x = abs(q.x) - 5.15;
    float zId = clamp(round(q.z / 2.2), -2.0, 8.0);
    q.z -= zId * 2.2;
    q.xz *= rot(0.10);
    float tower = sdRoundBox(q - vec3(0.0, 1.65, 0.0), vec3(0.55, 1.65, 0.62), 0.05);
    if (tower < res.x) res = vec2(tower, 2.0 + mod(abs(zId), 2.0));

    // Overhead industrial gantry ribs
    vec3 g = p;
    float gz = clamp(round(g.z / 4.4), 0.0, 4.0);
    g.z -= gz * 4.4;
    float arch = max(
        sdBox(g - vec3(0.0, 4.3, 0.0), vec3(5.5, 0.14, 0.16)),
        -sdBox(g - vec3(0.0, 3.8, 0.0), vec3(4.1, 0.6, 0.4))
    );
    if (arch < res.x) res = vec2(arch, 4.0);

    // Distant sovereign geometric core
    vec3 c = p - vec3(0.0, 2.05, 13.5);
    c.xy *= rot(0.55);
    c.xz *= rot(0.65);
    float ring1 = sdTorus(c, vec2(1.75, 0.055));
    vec3 c2 = c;
    c2.yz *= rot(1.57);
    float ring2 = sdTorus(c2, vec2(1.35, 0.045));
    float core = min(ring1, min(ring2, length(c) - 0.52));
    if (core < res.x) res = vec2(core, 5.0);

    return res;
}

vec3 calcNormal(vec3 p) {
    vec2 e = vec2(0.002, 0.0);
    return normalize(vec3(
        mapScene(p + e.xyy).x - mapScene(p - e.xyy).x,
        mapScene(p + e.yxy).x - mapScene(p - e.yxy).x,
        mapScene(p + e.yyx).x - mapScene(p - e.yyx).x
    ));
}

float calcAO(vec3 pos, vec3 nor) {
    float occ = 0.0, sca = 1.0;
    for (int i = 0; i < 5; i++) {
        float h = 0.03 + 0.12 * float(i) / 4.0;
        float d = mapScene(pos + h * nor).x;
        occ += (h - d) * sca;
        sca *= 0.85;
    }
    return clamp(1.0 - 2.2 * occ, 0.0, 1.0);
}

vec3 floorEmission(vec3 p) {
    vec2 g = abs(fract(p.xz * 0.5) - 0.5) / 0.5;
    float line = smoothstep(0.04, 0.0, min(g.x, g.y));
    // Glowing circuit bus lines running toward center core
    float busL = smoothstep(0.06, 0.0, abs(abs(p.x) - 2.35));
    float busInner = smoothstep(0.04, 0.0, abs(abs(p.x) - 1.55)) * step(4.0, p.z);
    float pulse = 0.55 + 0.45 * sin(p.z * 0.9 - abs(p.x) * 1.5);
    vec3 col = vec3(0.05, 0.55, 0.85) * line * 0.22;
    col += vec3(0.1, 0.9, 1.0) * busL * pulse * 1.1;
    col += vec3(0.92, 0.35, 0.98) * busInner * 0.9;
    return col * exp(-0.045 * max(p.z, 0.0));
}

vec3 towerEmission(vec3 p) {
    vec3 q = p;
    q.x = abs(q.x) - 5.15;
    float zId = clamp(round(q.z / 2.2), -2.0, 8.0);
    q.z -= zId * 2.2;
    q.xz *= rot(0.10);
    float strip = smoothstep(0.045, 0.01, abs(q.z)) * smoothstep(0.2, 0.25, p.y) * smoothstep(3.1, 2.95, p.y);
    float blades = step(0.38, fract(p.y * 5.5)) * smoothstep(0.50, 0.44, abs(q.x)) * step(q.x, -0.45);
    float leds = step(0.35, fract(p.y * 4.5 + zId * 0.37));
    vec3 tint = mix(vec3(0.13, 0.85, 0.98), vec3(0.91, 0.42, 0.98), mod(abs(zId), 2.0));
    return tint * (strip * (0.45 + 0.75 * leds) * 1.6 + blades * 0.55);
}

vec3 shade(vec3 ro, vec3 rd, out vec3 hitPos, out float hitMat) {
    float t = 0.02;
    hitMat = 0.0;
    vec3 glowAcc = vec3(0.0);
    for (int i = 0; i < 110; i++) {
        vec3 p = ro + rd * t;
        vec2 h = mapScene(p);
        float coreDist = length(p - vec3(0.0, 2.05, 13.5));
        glowAcc += vec3(0.18, 0.65, 1.0) * 0.011 / (0.35 + coreDist * coreDist * 0.18);
        glowAcc += vec3(0.85, 0.30, 0.95) * 0.006 / (0.6 + length(p - vec3(0.0, 1.2, 9.0)) * 0.45);
        if (h.x < 0.0025) {
            hitPos = p;
            hitMat = h.y;
            break;
        }
        t += h.x * 0.85;
        if (t > 28.0) break;
    }

    vec3 fogCol = mix(vec3(0.018, 0.03, 0.075), vec3(0.06, 0.03, 0.12), clamp(rd.y * 1.8 + 0.3, 0.0, 1.0));
    if (hitMat < 0.5) return fogCol + glowAcc;

    vec3 n = calcNormal(hitPos);
    float ao = calcAO(hitPos, n);
    vec3 l1 = normalize(vec3(-3.5, 4.5, 6.0) - hitPos);
    vec3 l2 = normalize(vec3(3.5, 3.5, 10.0) - hitPos);
    vec3 v = -rd;

    vec3 base = vec3(0.05, 0.065, 0.10);
    vec3 emis = vec3(0.0);
    float rough = 0.35;
    if (hitMat < 1.5) {
        float checker = 0.85 + 0.15 * mod(floor(hitPos.x) + floor(hitPos.z), 2.0);
        base = vec3(0.03, 0.04, 0.065) * checker;
        emis = floorEmission(hitPos);
        rough = 0.18;
    } else if (hitMat < 3.5) {
        base = vec3(0.055, 0.07, 0.11);
        emis = towerEmission(hitPos);
        rough = 0.28;
    } else if (hitMat < 4.5) {
        base = vec3(0.04, 0.05, 0.08);
    } else {
        base = vec3(0.1, 0.15, 0.25);
        emis = mix(vec3(0.15, 0.9, 1.0), vec3(0.95, 0.45, 1.0), 0.5 + 0.5 * n.x) * 2.2;
    }

    float diff1 = max(dot(n, l1), 0.0);
    float diff2 = max(dot(n, l2), 0.0);
    vec3 h1 = normalize(l1 + v);
    vec3 h2 = normalize(l2 + v);
    float spec1 = pow(max(dot(n, h1), 0.0), mix(90.0, 16.0, rough));
    float spec2 = pow(max(dot(n, h2), 0.0), mix(90.0, 16.0, rough));
    float fres = pow(1.0 - max(dot(n, v), 0.0), 4.0);

    vec3 col = base * (0.25 + diff1 * vec3(0.25, 0.75, 1.0) * 1.1 + diff2 * vec3(0.9, 0.35, 0.95) * 0.9) * ao;
    col += vec3(0.3, 0.85, 1.0) * spec1 * 0.7 + vec3(0.95, 0.45, 1.0) * spec2 * 0.55;
    col += mix(vec3(0.1, 0.7, 1.0), vec3(0.85, 0.35, 1.0), 0.5) * fres * 0.22 * ao;
    col += emis;

    float dist = length(hitPos - ro);
    col = mix(col, fogCol, 1.0 - exp(-0.0045 * dist * dist));
    return col + glowAcc;
}

vec3 renderRay(vec3 ro, vec3 rd) {
    vec3 hitPos;
    float hitMat;
    vec3 col = shade(ro, rd, hitPos, hitMat);
    // Planar reflection on polished industrial floor
    if (hitMat > 0.5 && hitMat < 1.5) {
        vec3 rPosDummy;
        float rMatDummy;
        vec3 rDir = reflect(rd, vec3(0.0, 1.0, 0.0));
        vec3 refl = shade(hitPos + vec3(0.0, 0.01, 0.0), rDir, rPosDummy, rMatDummy);
        float fres = 0.18 + 0.55 * pow(1.0 - max(-rd.y, 0.0), 4.0);
        col = mix(col, refl, fres * 0.55);
    }
    return col;
}

void main() {
    vec3 ro = vec3(0.0, 1.55, -2.4);
    vec3 ta = vec3(0.0, 1.68, 10.0);
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(ww, vec3(0.0, 1.0, 0.0)));
    vec3 vv = cross(uu, ww);

    vec3 tot = vec3(0.0);
    vec2 offs[4] = vec2[4](vec2(-0.375, -0.125), vec2(0.125, -0.375), vec2(0.375, 0.125), vec2(-0.125, 0.375));
    for (int s = 0; s < 4; s++) {
        vec2 uv = ((gl_FragCoord.xy + offs[s]) - 0.5 * u_res) / u_res.y;
        vec3 rd = normalize(uv.x * uu + uv.y * vv + 1.45 * ww);
        tot += renderRay(ro, rd);
    }
    vec3 col = tot * 0.25;

    // Darken center softly for crisp typography readability
    vec2 q = gl_FragCoord.xy / u_res - 0.5;
    float centerMask = exp(-dot(q * vec2(1.55, 2.3), q * vec2(1.55, 2.3)) * 2.6);
    col *= mix(1.0, 0.42, centerMask);

    col = aces(col * 1.25);
    col = pow(col, vec3(1.0 / 2.2));
    col += (hash21(gl_FragCoord.xy) - 0.5) * 0.012;
    fragColor = vec4(col, 1.0);
}
"""

EDGE_FRAG = COMMON_GLSL + r"""
float sdWorker(vec3 p) {
    float legs = min(
        sdCapsule(p, vec3(-0.12, 0.05, 0.0), vec3(-0.10, 0.82, 0.0), 0.10),
        sdCapsule(p, vec3(0.12, 0.05, 0.0), vec3(0.10, 0.82, 0.0), 0.10)
    );
    float torso = sdRoundBox(p - vec3(0.0, 1.16, 0.0), vec3(0.22, 0.30, 0.14), 0.08);
    float arms = min(
        sdCapsule(p, vec3(-0.26, 1.38, 0.0), vec3(-0.30, 0.88, 0.08), 0.075),
        sdCapsule(p, vec3(0.26, 1.38, 0.0), vec3(0.30, 0.88, 0.08), 0.075)
    );
    float head = length(p - vec3(0.0, 1.64, 0.0)) - 0.14;
    return min(min(legs, torso), min(arms, head));
}

float sdHelmet(vec3 p) {
    vec3 hp = p - vec3(0.0, 1.70, 0.0);
    float dome = max(length(hp) - 0.175, -hp.y);
    float brim = sdRoundBox(hp - vec3(0.0, 0.01, 0.03), vec3(0.18, 0.02, 0.21), 0.01);
    return min(dome, brim);
}

vec2 mapScene(vec3 p) {
    vec2 res = vec2(p.y, 1.0);

    // Hydraulic industrial press on right side of hall
    vec3 mp = p - vec3(2.35, 0.0, 4.2);
    float base = sdRoundBox(mp - vec3(0.0, 0.35, 0.0), vec3(1.35, 0.35, 1.05), 0.04);
    float pillars = min(
        sdRoundBox(mp - vec3(-1.05, 1.75, 0.0), vec3(0.18, 1.75, 0.72), 0.03),
        sdRoundBox(mp - vec3(1.05, 1.75, 0.0), vec3(0.18, 1.75, 0.72), 0.03)
    );
    float crown = sdRoundBox(mp - vec3(0.0, 3.35, 0.0), vec3(1.42, 0.35, 0.88), 0.05);
    float ram = sdRoundBox(mp - vec3(0.0, 2.25, 0.0), vec3(0.78, 0.42, 0.65), 0.04);
    float press = min(min(base, pillars), min(crown, ram));
    if (press < res.x) res = vec2(press, 2.0);

    // Safety bollards around hazard zone
    for (int i = 0; i < 3; i++) {
        vec3 bp = p - vec3(0.45, 0.52, 2.55 + float(i) * 1.55);
        float bollard = sdCapsule(bp, vec3(0.0, -0.5, 0.0), vec3(0.0, 0.45, 0.0), 0.065);
        if (bollard < res.x) res = vec2(bollard, 6.0);
    }

    // Worker 1 (compliant, wearing helmet & vest, outside hazard zone)
    vec3 w1 = p - vec3(-0.55, 0.0, 3.35);
    w1.xz *= rot(-0.35);
    float dW1 = sdWorker(w1);
    if (dW1 < res.x) res = vec2(dW1, 3.0);
    float dH1 = sdHelmet(w1);
    if (dH1 < res.x) res = vec2(dH1, 4.0);

    // Worker 2 (stepping into red forbidden press zone WITHOUT helmet -> violation!)
    vec3 w2 = p - vec3(0.95, 0.0, 2.85);
    w2.xz *= rot(0.45);
    float dW2 = sdWorker(w2);
    if (dW2 < res.x) res = vec2(dW2, 5.0);

    // Background industrial columns
    vec3 colP = p;
    colP.z -= 8.5;
    colP.x = mod(colP.x + 2.0, 4.0) - 2.0;
    float backWall = min(9.2 - p.z, sdBox(colP - vec3(0.0, 2.5, 0.0), vec3(0.28, 2.8, 0.28)));
    if (backWall < res.x) res = vec2(backWall, 2.0);

    return res;
}

vec3 calcNormal(vec3 p) {
    vec2 e = vec2(0.002, 0.0);
    return normalize(vec3(
        mapScene(p + e.xyy).x - mapScene(p - e.xyy).x,
        mapScene(p + e.yxy).x - mapScene(p - e.yxy).x,
        mapScene(p + e.yyx).x - mapScene(p - e.yyx).x
    ));
}

float softShadow(vec3 ro, vec3 rd) {
    float res = 1.0, t = 0.05;
    for (int i = 0; i < 28; i++) {
        float h = mapScene(ro + rd * t).x;
        res = min(res, 8.0 * h / t);
        t += clamp(h, 0.04, 0.35);
        if (res < 0.02 || t > 8.0) break;
    }
    return clamp(res, 0.0, 1.0);
}

void main() {
    // Camera positioned so industrial scene sits cleanly on the right 62% of the frame
    vec3 ro = vec3(-1.35, 2.65, -1.65);
    vec3 ta = vec3(-0.35, 1.15, 3.85);
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(vec3(0.0, 1.0, 0.0), ww));
    vec3 vv = cross(ww, uu);

    vec3 tot = vec3(0.0);
    vec2 offs[4] = vec2[4](vec2(-0.375, -0.125), vec2(0.125, -0.375), vec2(0.375, 0.125), vec2(-0.125, 0.375));
    for (int s = 0; s < 4; s++) {
        vec2 uv = ((gl_FragCoord.xy + offs[s]) - 0.5 * u_res) / u_res.y;
        vec3 rd = normalize(uv.x * uu + uv.y * vv + 1.55 * ww);

        float t = 0.02, mat = 0.0;
        vec3 p;
        vec3 glow = vec3(0.0);
        for (int i = 0; i < 100; i++) {
            p = ro + rd * t;
            vec2 h = mapScene(p);
            // Red volumetric hazard glow over forbidden press zone
            vec2 hz = max(abs(p.xz - vec2(2.05, 4.0)) - vec2(1.55, 1.65), 0.0);
            float hzDist = length(vec3(hz.x, max(p.y - 0.35, 0.0), hz.y));
            glow += vec3(1.0, 0.22, 0.12) * 0.0055 / (0.25 + hzDist * hzDist * 1.4);
            if (h.x < 0.0025) { mat = h.y; break; }
            t += h.x * 0.85;
            if (t > 20.0) break;
        }

        vec3 sky = vec3(0.02, 0.03, 0.055);
        vec3 col = sky;
        if (mat > 0.5) {
            vec3 n = calcNormal(p);
            vec3 l1 = normalize(vec3(-1.5, 6.0, 1.0) - p);
            float sh = softShadow(p + n * 0.01, l1);
            float diff = max(dot(n, l1), 0.0) * sh;
            vec3 h1 = normalize(l1 - rd);
            float spec = pow(max(dot(n, h1), 0.0), 48.0) * sh;

            vec3 base = vec3(0.07, 0.08, 0.105);
            vec3 emis = vec3(0.0);
            if (mat < 1.5) {
                // Epoxy factory floor with grid + glowing red forbidden zone border
                vec2 g = abs(fract(p.xz) - 0.5);
                float grid = smoothstep(0.02, 0.0, min(g.x, g.y));
                base = vec3(0.035, 0.042, 0.06) + vec3(0.02, 0.04, 0.06) * grid;
                vec2 dZone = abs(p.xz - vec2(2.05, 4.0)) - vec2(1.55, 1.65);
                float zBox = max(dZone.x, dZone.y);
                float border = smoothstep(0.06, 0.0, abs(zBox));
                float inside = smoothstep(0.02, -0.02, zBox);
                float stripes = step(0.5, fract((p.x + p.z) * 2.5));
                emis += vec3(1.0, 0.18, 0.12) * border * 1.9;
                emis += vec3(0.95, 0.15, 0.08) * inside * (0.14 + 0.14 * stripes);
                // Safe walkway line
                float safeLine = smoothstep(0.04, 0.0, abs(p.x + 1.15));
                emis += vec3(0.15, 0.85, 0.55) * safeLine * 0.55;
            } else if (mat < 2.5) {
                base = vec3(0.075, 0.085, 0.11);
                // Press status beacon
                if (p.y > 1.9 && p.y < 2.5 && abs(p.x - 2.35) < 0.82) {
                    emis += vec3(1.0, 0.45, 0.08) * 0.35;
                }
            } else if (mat < 3.5) {
                // Worker 1 with hi-vis vest
                base = (p.y > 0.92 && p.y < 1.40) ? vec3(0.95, 0.72, 0.08) : vec3(0.12, 0.18, 0.28);
                if (abs(p.y - 1.08) < 0.03 || abs(p.y - 1.25) < 0.03) emis += vec3(0.9, 0.95, 0.5) * 0.6;
            } else if (mat < 4.5) {
                base = vec3(1.0, 0.76, 0.06);
                emis = vec3(0.45, 0.30, 0.02);
            } else if (mat < 5.5) {
                // Worker 2 in violation (no helmet, dark jacket)
                base = (p.y > 0.92 && p.y < 1.40) ? vec3(0.22, 0.24, 0.30) : vec3(0.12, 0.14, 0.20);
                if (p.y > 1.50) base = vec3(0.55, 0.40, 0.32);
            } else {
                // Safety bollard yellow/black
                float band = step(0.45, fract(p.y * 3.5));
                base = mix(vec3(0.06, 0.06, 0.07), vec3(0.98, 0.72, 0.05), band);
                if (p.y > 0.90) emis = vec3(1.0, 0.35, 0.05) * 1.6;
            }

            col = base * (0.28 + diff * vec3(0.95, 0.96, 1.0) * 1.15) + vec3(0.9, 0.95, 1.0) * spec * 0.45 + emis;
            float dist = length(p - ro);
            col = mix(col, sky, 1.0 - exp(-0.008 * dist * dist));
        }
        tot += col + glow;
    }
    vec3 col = tot * 0.25;
    float leftFade = smoothstep(0.05, 0.48, gl_FragCoord.x / u_res.x);
    col *= mix(0.28, 1.0, leftFade);
    col = aces(col * 1.25);
    col = pow(col, vec3(1.0 / 2.2));
    fragColor = vec4(col, 1.0);
}
"""

SIBER_FRAG = COMMON_GLSL + r"""
vec2 mapScene(vec3 p) {
    vec2 res = vec2(p.y, 1.0);

    // Local GPU SOC Server Rack on the right
    vec3 rp = p - vec3(3.35, 1.55, 3.55);
    rp.xz *= rot(-0.38);
    float rack = sdRoundBox(rp, vec3(0.68, 1.55, 0.62), 0.05);
    if (rack < res.x) res = vec2(rack, 2.0);

    // Secondary storage rack behind
    vec3 rp2 = p - vec3(4.35, 1.45, 4.45);
    rp2.xz *= rot(-0.38);
    float rack2 = sdRoundBox(rp2, vec3(0.62, 1.45, 0.58), 0.05);
    if (rack2 < res.x) res = vec2(rack2, 2.0);

    // Translucent holographic defense shield shell guarding the rack
    vec3 sp = p - vec3(1.15, 1.35, 3.25);
    float shieldShell = abs(length(sp) - 1.12) - 0.024;
    // Cut open back side toward rack so it forms a forward-facing dome
    shieldShell = max(shieldShell, dot(normalize(sp + 1e-4), normalize(vec3(0.92, -0.05, 0.25))) - 0.18);
    if (shieldShell < res.x) res = vec2(shieldShell, 3.0);

    // Incoming red cyber attack projectiles from left/front deflecting at shield
    vec3 a1 = p - vec3(-0.35, 1.50, 2.85);
    vec3 a2 = p - vec3(0.05, 1.88, 3.30);
    vec3 a3 = p - vec3(-0.12, 0.95, 3.05);
    float attacks = min(
        sdCapsule(a1, vec3(-0.65, 0.12, -0.2), vec3(0.35, -0.05, 0.1), 0.045),
        min(
            sdCapsule(a2, vec3(-0.75, 0.18, -0.15), vec3(0.15, -0.02, 0.05), 0.045),
            sdCapsule(a3, vec3(-0.55, -0.05, -0.15), vec3(0.22, 0.02, 0.08), 0.045)
        )
    );
    if (attacks < res.x) res = vec2(attacks, 4.0);

    return res;
}

vec3 calcNormal(vec3 p) {
    vec2 e = vec2(0.002, 0.0);
    return normalize(vec3(
        mapScene(p + e.xyy).x - mapScene(p - e.xyy).x,
        mapScene(p + e.yxy).x - mapScene(p - e.yxy).x,
        mapScene(p + e.yyx).x - mapScene(p - e.yyx).x
    ));
}

vec3 traceOnce(vec3 ro, vec3 rd, out vec3 hitP, out float hitM) {
    float t = 0.02;
    hitM = 0.0;
    vec3 glow = vec3(0.0);
    for (int i = 0; i < 100; i++) {
        vec3 p = ro + rd * t;
        vec2 h = mapScene(p);
        // Emerald shield volumetric aura
        float sd = abs(length(p - vec3(1.15, 1.35, 3.25)) - 1.12);
        if (p.x < 2.0 && p.y > 0.05) {
            glow += vec3(0.08, 0.95, 0.62) * 0.0026 / (0.08 + sd * sd * 6.5);
        }
        // Crimson impact flash where attack hits shield
        float imp = length(p - vec3(0.10, 1.45, 2.92));
        glow += vec3(1.0, 0.2, 0.25) * 0.009 / (0.12 + imp * imp * 3.5);
        if (h.x < 0.0025) { hitP = p; hitM = h.y; break; }
        t += h.x * 0.8;
        if (t > 20.0) break;
    }

    vec3 bg = vec3(0.012, 0.028, 0.035);
    if (hitM < 0.5) return bg + glow;

    vec3 n = calcNormal(hitP);
    vec3 l1 = normalize(vec3(1.2, 4.0, 1.5) - hitP);
    float diff = max(dot(n, l1), 0.0);
    vec3 base = vec3(0.03, 0.05, 0.06);
    vec3 emis = vec3(0.0);

    if (hitM < 1.5) {
        vec2 g = abs(fract(hitP.xz * 0.8) - 0.5);
        float grid = smoothstep(0.025, 0.0, min(g.x, g.y));
        base = vec3(0.02, 0.032, 0.04) + vec3(0.02, 0.08, 0.06) * grid;
        // Clean filtered signal line entering GPU rack
        float cleanBus = smoothstep(0.045, 0.0, abs(hitP.z - 3.45)) * smoothstep(1.1, 3.2, hitP.x);
        emis += vec3(0.15, 0.98, 0.68) * cleanBus * 1.6;
    } else if (hitM < 2.5) {
        base = vec3(0.04, 0.055, 0.07);
        vec3 rp = hitP - vec3(3.35, 1.55, 3.55);
        rp.xz *= rot(-0.38);
        vec3 rp2 = hitP - vec3(4.35, 1.45, 4.45);
        rp2.xz *= rot(-0.38);
        // Glowing emerald local-LLM GPU blades on front face
        if (rp.z < -0.56 && abs(rp.x) < 0.52 && abs(rp.y) < 1.32) {
            float blade = step(0.32, fract((rp.y + 1.5) * 6.5));
            float bar = smoothstep(0.48, 0.1, abs(rp.x));
            emis += vec3(0.12, 0.98, 0.65) * blade * (0.5 + 0.85 * bar) * 1.85;
        }
        if (rp2.z < -0.52 && abs(rp2.x) < 0.48 && abs(rp2.y) < 1.22) {
            float blade2 = step(0.35, fract((rp2.y + 1.4) * 6.5));
            emis += vec3(0.08, 0.78, 0.58) * blade2 * 0.95;
        }
    } else if (hitM < 3.5) {
        // Hex-like lattice pattern on translucent shield
        vec3 sp = hitP - vec3(1.15, 1.35, 3.25);
        float lat = abs(sin(sp.x * 16.0) * sin(sp.y * 16.0) * sin(sp.z * 16.0));
        float rim = pow(1.0 - abs(dot(n, -rd)), 2.5);
        float web = smoothstep(0.18, 0.02, lat);
        emis = vec3(0.12, 1.0, 0.68) * (0.28 + 1.15 * web + 1.35 * rim);
        // Red shockwave ring near impact point
        float impRing = abs(length(hitP - vec3(0.10, 1.45, 2.92)) - 0.36);
        emis += vec3(1.0, 0.25, 0.28) * smoothstep(0.08, 0.0, impRing) * 2.4;
    } else {
        emis = vec3(1.0, 0.18, 0.22) * 3.0;
    }

    vec3 col = base * (0.3 + diff * 0.9) + emis;
    float dist = length(hitP - ro);
    col = mix(col, bg, 1.0 - exp(-0.008 * dist * dist));
    return col + glow;
}

void main() {
    vec3 ro = vec3(-0.95, 1.85, -1.35);
    vec3 ta = vec3(0.15, 1.32, 3.35);
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(vec3(0.0, 1.0, 0.0), ww));
    vec3 vv = cross(ww, uu);

    vec3 tot = vec3(0.0);
    vec2 offs[4] = vec2[4](vec2(-0.375, -0.125), vec2(0.125, -0.375), vec2(0.375, 0.125), vec2(-0.125, 0.375));
    for (int s = 0; s < 4; s++) {
        vec2 uv = ((gl_FragCoord.xy + offs[s]) - 0.5 * u_res) / u_res.y;
        vec3 rd = normalize(uv.x * uu + uv.y * vv + 1.5 * ww);
        vec3 hp, dm;
        float hm, dm2;
        vec3 c = traceOnce(ro, rd, hp, hm);
        if (hm > 0.5 && hm < 1.5) {
            vec3 refl = traceOnce(hp + vec3(0.0, 0.01, 0.0), reflect(rd, vec3(0.0, 1.0, 0.0)), dm, dm2);
            c = mix(c, refl, 0.35);
        }
        tot += c;
    }
    vec3 col = tot * 0.25;
    float leftFade = smoothstep(0.05, 0.46, gl_FragCoord.x / u_res.x);
    col *= mix(0.25, 1.0, leftFade);
    col = aces(col * 1.2);
    col = pow(col, vec3(1.0 / 2.2));
    fragColor = vec4(col, 1.0);
}
"""

QOPT_FRAG = COMMON_GLSL + r"""
// Returns 1.0 if rack index i (0..7) is awake, 0.0 if in sleep mode
float isAwake(float idx) {
    // Racks 1, 2, 6 are put into deep SLEEP mode; others active!
    return (abs(idx - 1.0) < 0.2 || abs(idx - 2.0) < 0.2 || abs(idx - 6.0) < 0.2) ? 0.0 : 1.0;
}

vec2 mapScene(vec3 p) {
    vec2 res = vec2(p.y, 1.0);

    // 8 3D server racks arranged in a sleek arc on the right side
    for (int i = 0; i < 8; i++) {
        float fi = float(i);
        vec3 pos = vec3(0.38 + fi * 0.62, 1.18, 3.25 + sin(fi * 0.42) * 0.65);
        vec3 rp = p - pos;
        rp.xz *= rot(-0.18 + fi * 0.04);
        float d = sdRoundBox(rp, vec3(0.24, 1.18, 0.40), 0.035);
        if (d < res.x) res = vec2(d, 10.0 + fi);
    }

    // Floating 3D RL optimization energy curve in front/above the racks
    if (p.x > 0.1 && p.x < 5.0 && p.y > 1.8 && p.y < 3.3 && abs(p.z - 2.65) < 0.9) {
        float curveY = 2.48 + 0.30 * sin((p.x - 0.3) * 1.45 - 0.5);
        float curveZ = 2.55 + 0.20 * sin(p.x * 0.6);
        float tube = length(vec2(p.y - curveY, p.z - curveZ)) - 0.035;
        if (tube < res.x) res = vec2(tube, 2.0);
    }

    return res;
}

vec3 calcNormal(vec3 p) {
    vec2 e = vec2(0.002, 0.0);
    return normalize(vec3(
        mapScene(p + e.xyy).x - mapScene(p - e.xyy).x,
        mapScene(p + e.yxy).x - mapScene(p - e.yxy).x,
        mapScene(p + e.yyx).x - mapScene(p - e.yyx).x
    ));
}

vec3 traceOnce(vec3 ro, vec3 rd, out vec3 hitP, out float hitM) {
    float t = 0.02;
    hitM = 0.0;
    vec3 glow = vec3(0.0);
    for (int i = 0; i < 100; i++) {
        vec3 p = ro + rd * t;
        vec2 h = mapScene(p);
        // Volumetric glow along the 3D RL load curve
        float cx = clamp(p.x, 0.25, 4.85);
        float curveY = 2.48 + 0.30 * sin((cx - 0.3) * 1.45 - 0.5);
        float curveZ = 2.55 + 0.20 * sin(cx * 0.6);
        float cd = length(vec3(max(max(0.25 - p.x, p.x - 4.85), 0.0), p.y - curveY, p.z - curveZ));
        vec3 gTint = mix(vec3(0.2, 0.85, 1.0), vec3(0.72, 0.42, 1.0), 0.5 + 0.5 * sin(p.x));
        glow += gTint * 0.0038 / (0.09 + cd * cd * 5.0);
        if (h.x < 0.0025) { hitP = p; hitM = h.y; break; }
        t += h.x * 0.82;
        if (t > 20.0) break;
    }

    vec3 bg = vec3(0.016, 0.015, 0.042);
    if (hitM < 0.5) return bg + glow;

    vec3 n = calcNormal(hitP);
    vec3 l1 = normalize(vec3(1.5, 5.0, 0.5) - hitP);
    float diff = max(dot(n, l1), 0.0);
    vec3 base = vec3(0.035, 0.04, 0.07);
    vec3 emis = vec3(0.0);

    if (hitM < 1.5) {
        vec2 g = abs(fract(hitP.xz * 0.9) - 0.5);
        float grid = smoothstep(0.025, 0.0, min(g.x, g.y));
        base = vec3(0.022, 0.024, 0.048) + vec3(0.04, 0.03, 0.09) * grid;
    } else if (hitM < 2.5) {
        emis = mix(vec3(0.25, 0.9, 1.0), vec3(0.82, 0.48, 1.0), 0.5 + 0.5 * sin(hitP.x)) * 2.8;
    } else {
        float idx = round(hitM - 10.0);
        float awake = isAwake(idx);
        vec3 pos = vec3(0.38 + idx * 0.62, 1.18, 3.25 + sin(idx * 0.42) * 0.65);
        vec3 rp = hitP - pos;
        rp.xz *= rot(-0.18 + idx * 0.04);
        base = awake > 0.5 ? vec3(0.055, 0.06, 0.11) : vec3(0.022, 0.026, 0.042);
        // Front server blades
        if (rp.z < -0.36 && abs(rp.x) < 0.19 && abs(rp.y) < 1.05) {
            float slot = step(0.35, fract((rp.y + 1.15) * 7.5));
            if (awake > 0.5) {
                vec3 bladeCol = mix(vec3(0.68, 0.42, 1.0), vec3(0.2, 0.88, 1.0), fract(idx * 0.37));
                emis += bladeCol * slot * 1.75;
            } else {
                // Sleeping server: powered down, tiny single amber standby dot at top
                float standby = smoothstep(0.05, 0.01, length(vec2(rp.x + 0.12, rp.y - 0.92)));
                emis += vec3(1.0, 0.68, 0.15) * standby * 2.0;
                emis += vec3(0.06, 0.10, 0.22) * slot * 0.18;
            }
        }
    }

    vec3 col = base * (0.28 + diff * 0.95) + emis;
    float dist = length(hitP - ro);
    col = mix(col, bg, 1.0 - exp(-0.008 * dist * dist));
    return col + glow;
}

void main() {
    vec3 ro = vec3(0.25, 2.05, -1.75);
    vec3 ta = vec3(1.35, 1.35, 3.25);
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(vec3(0.0, 1.0, 0.0), ww));
    vec3 vv = cross(ww, uu);

    vec3 tot = vec3(0.0);
    vec2 offs[4] = vec2[4](vec2(-0.375, -0.125), vec2(0.125, -0.375), vec2(0.375, 0.125), vec2(-0.125, 0.375));
    for (int s = 0; s < 4; s++) {
        vec2 uv = ((gl_FragCoord.xy + offs[s]) - 0.5 * u_res) / u_res.y;
        vec3 rd = normalize(uv.x * uu + uv.y * vv + 1.48 * ww);
        vec3 hp, dm;
        float hm, dm2;
        vec3 c = traceOnce(ro, rd, hp, hm);
        if (hm > 0.5 && hm < 1.5) {
            vec3 refl = traceOnce(hp + vec3(0.0, 0.01, 0.0), reflect(rd, vec3(0.0, 1.0, 0.0)), dm, dm2);
            c = mix(c, refl, 0.38);
        }
        tot += c;
    }
    vec3 col = tot * 0.25;
    float leftFade = smoothstep(0.05, 0.45, gl_FragCoord.x / u_res.x);
    col *= mix(0.26, 1.0, leftFade);
    col = aces(col * 1.22);
    col = pow(col, vec3(1.0 / 2.2));
    fragColor = vec4(col, 1.0);
}
"""

HTML_TEMPLATE = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {w}px; height: {h}px; overflow: hidden; background: #050814;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; color: #f8fafc;
    position: relative;
  }}
  canvas {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; }}
  .frame-border {{
    position: absolute; inset: 0; border-radius: 18px;
    border: 1px solid rgba(148, 163, 184, 0.22);
    box-shadow: inset 0 0 60px rgba(2, 6, 23, 0.65);
    pointer-events: none;
  }}
  {extra_css}
</style>
</head>
<body>
  <canvas id="gl" width="{cw}" height="{ch}"></canvas>
  {overlay_html}
  <div class="frame-border"></div>
<script>
const canvas = document.getElementById('gl');
const gl = canvas.getContext('webgl2', {{ antialias: false, preserveDrawingBuffer: true }});
const vsSrc = `#version 300 es
in vec2 a_pos;
void main() {{ gl_Position = vec4(a_pos, 0.0, 1.0); }}`;
const fsSrc = {frag_json};
function compile(type, src) {{
  const sh = gl.createShader(type);
  gl.shaderSource(sh, src);
  gl.compileShader(sh);
  if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {{
    throw new Error(gl.getShaderInfoLog(sh));
  }}
  return sh;
}}
const prog = gl.createProgram();
gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
gl.linkProgram(prog);
if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {{
  throw new Error(gl.getProgramInfoLog(prog));
}}
gl.useProgram(prog);
const buf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
const loc = gl.getAttribLocation(prog, 'a_pos');
gl.enableVertexAttribArray(loc);
gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
gl.viewport(0, 0, canvas.width, canvas.height);
gl.uniform2f(gl.getUniformLocation(prog, 'u_res'), canvas.width, canvas.height);
gl.drawArrays(gl.TRIANGLES, 0, 3);
gl.finish();
window.__RENDER_DONE = true;
</script>
</body>
</html>
"""

BANNER_CSS = """
  .hero {
    position: absolute; inset: 0; display: flex; flex-direction: column;
    align-items: center; justify-content: center; text-align: center; padding: 24px 48px;
  }
  .kicker {
    font-size: 15px; font-weight: 700; letter-spacing: 6px; color: #94a3b8;
    text-transform: uppercase; margin-bottom: 14px;
    text-shadow: 0 2px 12px rgba(0,0,0,0.9);
  }
  .title {
    font-size: 74px; font-weight: 900; letter-spacing: 2px; line-height: 1.04;
    background: linear-gradient(92deg, #22d3ee 0%, #a5b4fc 48%, #f0abfc 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    filter: drop-shadow(0 8px 28px rgba(2, 6, 23, 0.95));
    margin-bottom: 14px;
  }
  .sub {
    font-size: 26px; font-weight: 600; color: #f1f5f9;
    text-shadow: 0 4px 18px rgba(0,0,0,0.95); margin-bottom: 20px;
  }
  .term {
    font-family: 'Cascadia Code', Consolas, monospace; font-size: 16px;
    color: #67e8f9; background: rgba(2, 6, 23, 0.72);
    border: 1px solid rgba(34, 211, 238, 0.38); border-radius: 10px;
    padding: 9px 20px; backdrop-filter: blur(8px); margin-bottom: 24px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.55);
  }
  .pills { display: flex; gap: 14px; }
  .pill {
    font-size: 13px; font-weight: 800; letter-spacing: 2px; padding: 8px 20px;
    border-radius: 999px; backdrop-filter: blur(8px);
    background: rgba(15, 23, 42, 0.72);
  }
  .c1 { color: #67e8f9; border: 1px solid rgba(34,211,238,0.65); }
  .c2 { color: #a5b4fc; border: 1px solid rgba(129,140,248,0.65); }
  .c3 { color: #f0abfc; border: 1px solid rgba(232,121,249,0.65); }
  .c4 { color: #fcd34d; border: 1px solid rgba(251,191,36,0.65); }
"""

BANNER_HTML = """
  <div class="hero">
    <div class="kicker">0 → 1 · EĞİTİM VE İCRA MÜFREDATI</div>
    <div class="title">AUTONOMOUS-FOUNDERS</div>
    <div class="sub">Bilişim ve Deep-Tech Girişimciliği Müfredatı</div>
    <div class="term">&gt; bir yazılımcı kod yazar, otonom kurucu ekosistem tasarlar_</div>
    <div class="pills">
      <span class="pill c1">EDGE-AI</span>
      <span class="pill c2">DEEP-TECH</span>
      <span class="pill c3">B2B SAHA</span>
      <span class="pill c4">AIR-GAPPED</span>
    </div>
  </div>
"""

CARD_CSS = """
  .panel {
    position: absolute; left: 36px; top: 34px; bottom: 34px; width: 500px;
    background: rgba(5, 10, 24, 0.78); backdrop-filter: blur(12px);
    border: 1px solid rgba(148, 163, 184, 0.22); border-left: 4px solid var(--accent);
    border-radius: 16px; padding: 26px 28px; display: flex; flex-direction: column;
    justify-content: space-between; box-shadow: 0 20px 50px rgba(0,0,0,0.65);
  }
  .tag { font-size: 13px; font-weight: 800; letter-spacing: 3px; color: var(--accent); }
  .name { font-size: 46px; font-weight: 900; color: #f8fafc; line-height: 1.08; margin: 6px 0; }
  .desc { font-size: 17px; color: #cbd5e1; line-height: 1.4; }
  .term {
    font-family: 'Cascadia Code', Consolas, monospace; font-size: 12.5px;
    background: rgba(2, 6, 23, 0.88); border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px; padding: 12px 14px; line-height: 1.55; color: #94a3b8;
    white-space: nowrap;
  }
  .term b { color: var(--accent); font-weight: 700; }
  .hud-tag {
    position: absolute; font-family: 'Cascadia Code', Consolas, monospace;
    font-size: 12px; font-weight: 700; padding: 5px 10px; border-radius: 6px;
    background: rgba(2, 6, 23, 0.82); backdrop-filter: blur(6px);
    box-shadow: 0 6px 18px rgba(0,0,0,0.6);
  }
  .bbox {
    position: absolute; border-radius: 6px; pointer-events: none;
  }
"""


def build_specs() -> list[tuple[str, int, int, str, str, str]]:
    return [
        ("banner", 1400, 460, BANNER_FRAG, BANNER_CSS, BANNER_HTML),
        (
            "edge-sentinel",
            1400,
            400,
            EDGE_FRAG,
            ":root { --accent: #fbbf24; }" + CARD_CSS,
            """
            <div class="panel">
              <div>
                <div class="tag">EDGE-AI · GÖRÜNTÜ İŞLEME · ENDÜSTRİ 4.0</div>
                <div class="name">Edge-Sentinel</div>
                <div class="desc">
                  Buluta veri çıkarmadan baret, yelek ve tehlikeli bölge ihlallerini
                  milisaniyeler içinde yakalayan saha denetim ağı.
                </div>
              </div>
              <div class="term">
                $ python projects/edge-sentinel/main.py --seed 1<br>
                <b>[ALARM]</b> Baret ihlali · Yasak bölge: Pres Hattı (0.04 ms)
              </div>
            </div>
            <div class="bbox" style="left:632px; top:124px; width:100px; height:226px;
              border:2px solid rgba(74,222,128,0.85); box-shadow:0 0 18px rgba(74,222,128,0.25);"></div>
            <div class="bbox" style="left:822px; top:140px; width:104px; height:224px;
              border:2px dashed rgba(248,113,113,0.92); box-shadow:0 0 22px rgba(248,113,113,0.35);"></div>
            <div class="hud-tag" style="left:590px; top:92px; color:#4ade80;
              border:1px solid rgba(74,222,128,0.65);">KKD TAM · BARET + YELEK [0.96]</div>
            <div class="hud-tag" style="left:822px; top:106px; color:#f87171;
              border:1px solid rgba(248,113,113,0.8);">! İHLAL: BARET YOK · PRES HATTI</div>
            """,
        ),
        (
            "siber-akinci",
            1400,
            400,
            SIBER_FRAG,
            ":root { --accent: #34d399; }" + CARD_CSS,
            """
            <div class="panel">
              <div>
                <div class="tag">SİBER GÜVENLİK · YEREL LLM · AIR-GAPPED</div>
                <div class="name">Siber-Akıncı</div>
                <div class="desc">
                  Log gürültüsünü kurum dışına çıkarmadan süzen, yanlış alarmları eleyip
                  gerçek tehditleri raporlayan SOC ajanı.
                </div>
              </div>
              <div class="term">
                $ python projects/siber-akinci/agent.py<br>
                <b>[CRITICAL]</b> 203.0.113.45 · MITRE T1110 Brute Force → Giriş
              </div>
            </div>
            <div class="hud-tag" style="left:650px; top:72px; color:#f87171;
              border:1px solid rgba(248,113,113,0.75);">GÜRÜLTÜ &amp; SALDIRI ENGELLENDİ</div>
            <div class="hud-tag" style="left:1065px; top:62px; color:#34d399;
              border:1px solid rgba(52,211,153,0.75);">YEREL GPU · 6 GERÇEK BULGU</div>
            """,
        ),
        (
            "q-optimize",
            1400,
            400,
            QOPT_FRAG,
            ":root { --accent: #a78bfa; }" + CARD_CSS,
            """
            <div class="panel">
              <div>
                <div class="tag">REINFORCEMENT LEARNING · VERİ MERKEZİ</div>
                <div class="name">Q-Optimize</div>
                <div class="desc">
                  Yük ve tarifeye göre hangi sunucunun uyku moduna geçeceğini
                  Q-learning ile öğrenen otonom enerji tahsis motoru.
                </div>
              </div>
              <div class="term">
                $ python projects/q-optimize/optimizer.py --servers 8<br>
                <b>[TASARRUF %15.0]</b> 672.1 → 555.7 kWh · SLA %99.98
              </div>
            </div>
            <div class="hud-tag" style="left:725px; top:48px; color:#c4b5fd;
              border:1px solid rgba(196,181,253,0.7);">24s YÜK &amp; TARİFE EĞRİSİ (RL POLİTİKASI)</div>
            <div class="hud-tag" style="left:790px; bottom:38px; color:#fcd34d;
              border:1px solid rgba(251,191,36,0.65);">3 SUNUCU UYKU MODUNDA · 5 AKTİF</div>
            """,
        ),
    ]


def main() -> None:
    import json
    import tempfile

    ASSETS.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome",
            args=["--use-gl=angle", "--use-angle=d3d11", "--ignore-gpu-blocklist"],
        )
        for name, w, h, frag, css, html_overlay in build_specs():
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            errors: list[str] = []
            page.on("pageerror", lambda e, errs=errors: errs.append(str(e)))
            html = HTML_TEMPLATE.format(
                w=w,
                h=h,
                cw=w * 2,
                ch=h * 2,
                frag_json=json.dumps(frag),
                extra_css=css,
                overlay_html=html_overlay,
            )
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
                tmp.write(html)
                tmp_path = Path(tmp.name)
            try:
                page.goto(tmp_path.as_uri())
                if errors:
                    raise RuntimeError(f"{name} shader error: {errors[0]}")
                page.wait_for_function("() => window.__RENDER_DONE === true", timeout=15000)
                raw_png = ASSETS / f"_{name}_raw.png"
                page.screenshot(path=str(raw_png), omit_background=True)
            finally:
                page.close()
                tmp_path.unlink(missing_ok=True)

            out_png = ASSETS / f"{name}.png"
            with Image.open(raw_png) as im:
                resized = im.resize((w, h), Image.Resampling.LANCZOS)
                resized.save(out_png, format="PNG", optimize=True)
            raw_png.unlink(missing_ok=True)
            print(f"{out_png.name}: {out_png.stat().st_size // 1024} KB ({w}x{h})")
        browser.close()


if __name__ == "__main__":
    main()
