#!/usr/bin/env python3
"""Ray tracer: spheres, planes, reflections, shadows, Phong lighting."""
import sys, math

class Vec3:
    def __init__(self, x=0,y=0,z=0): self.x,self.y,self.z = x,y,z
    def __add__(s,o): return Vec3(s.x+o.x,s.y+o.y,s.z+o.z)
    def __sub__(s,o): return Vec3(s.x-o.x,s.y-o.y,s.z-o.z)
    def __mul__(s,t): return Vec3(s.x*t,s.y*t,s.z*t) if isinstance(t,(int,float)) else Vec3(s.x*t.x,s.y*t.y,s.z*t.z)
    def dot(s,o): return s.x*o.x+s.y*o.y+s.z*o.z
    def length(s): return math.sqrt(s.dot(s))
    def normalize(s):
        l=s.length(); return Vec3(s.x/l,s.y/l,s.z/l) if l>0 else Vec3()
    def clamp(s): return Vec3(min(1,max(0,s.x)),min(1,max(0,s.y)),min(1,max(0,s.z)))

class Sphere:
    def __init__(s, center, radius, color, specular=50, reflective=0):
        s.c,s.r,s.color,s.spec,s.refl = center,radius,color,specular,reflective
    def intersect(s, origin, direction):
        oc = origin - s.c; a = direction.dot(direction)
        b = 2*oc.dot(direction); c = oc.dot(oc)-s.r**2
        d = b*b-4*a*c
        if d < 0: return None
        t = (-b-math.sqrt(d))/(2*a)
        return t if t > 0.001 else None

def trace(origin, direction, spheres, light, depth=3):
    nearest = None; min_t = float('inf')
    for s in spheres:
        t = s.intersect(origin, direction)
        if t and t < min_t: min_t = t; nearest = s
    if not nearest: return Vec3(0.1, 0.1, 0.2)  # sky
    hit = origin + direction * min_t
    normal = (hit - nearest.c).normalize()
    to_light = (light - hit).normalize()
    # Diffuse
    diff = max(0, normal.dot(to_light))
    # Specular
    reflect_dir = normal * (2 * normal.dot(to_light)) - to_light
    spec = max(0, reflect_dir.dot(direction * -1)) ** nearest.spec
    # Shadow
    shadow = 0.3
    for s in spheres:
        if s != nearest and s.intersect(hit + normal*0.001, to_light): shadow = 0.1; break
    color = nearest.color * (diff * shadow + 0.1) + Vec3(1,1,1) * (spec * 0.5)
    # Reflection
    if nearest.refl > 0 and depth > 0:
        refl_dir = direction - normal * (2 * direction.dot(normal))
        refl_color = trace(hit + normal*0.001, refl_dir, spheres, light, depth-1)
        color = color * (1-nearest.refl) + refl_color * nearest.refl
    return color.clamp()

def main():
    spheres = [
        Sphere(Vec3(0,-1,5), 1, Vec3(1,0.2,0.2), 100, 0.3),
        Sphere(Vec3(2,0,6), 1, Vec3(0.2,1,0.2), 50, 0.1),
        Sphere(Vec3(-2,0,4), 1, Vec3(0.2,0.2,1), 200, 0.5),
        Sphere(Vec3(0,-5001,0), 5000, Vec3(0.8,0.8,0.3), 10, 0),  # ground
    ]
    light = Vec3(2, 5, -3); w, h = 60, 25
    chars = " .:-=+*#%@"
    for y in range(h):
        row = ""
        for x in range(w):
            dx = (x-w/2)/w; dy = -(y-h/2)/h
            direction = Vec3(dx, dy, 1).normalize()
            color = trace(Vec3(0,1,0), direction, spheres, light)
            brightness = 0.299*color.x + 0.587*color.y + 0.114*color.z
            row += chars[min(int(brightness*len(chars)), len(chars)-1)]
        print(row)

if __name__ == "__main__": main()
