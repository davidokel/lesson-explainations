"""Check teaching invariants on the Three.js scenes without a browser."""

from pathlib import Path
import subprocess
import unittest


def run_scene(script):
    subprocess.run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
        import * as T from 'three';
        import assert from 'node:assert/strict';
        import {build as gears} from './engines/gears.js';
        import {build as pendulum} from './engines/pendulum.js';
        const camera = new T.PerspectiveCamera(40,16/9,.05,300);
        const near = (x,y,tol=1e-9)=>assert(Math.abs(x-y)<tol, x+' vs '+y);
        """
            + script,
        ],
        cwd=Path(__file__).resolve().parents[1],
        check=True,
    )


@unittest.skipUnless(
    (Path(__file__).resolve().parents[1] / "node_modules/three").is_dir(),
    "Run npm ci for Three.js tests",
)
class Mechanics(unittest.TestCase):
    def test_mesh(self):
        run_scene("""
        for (const [driver,follower] of [[36,18],[30,25]]) {
            const scene=new T.Scene();
            const draw=gears(T,scene,camera,{driver,follower});
            const [a,b]=scene.children.filter(c=>c.isGroup);
            near(b.position.x-a.position.x,(driver+follower)*.04);
            draw(0,0);
            const start=b.rotation.z;
            // One tooth faces the other wheel's gap, including for odd counts.
            near(Math.cos((Math.PI-start)*follower),-1);
            for (const t of [4,0,.5,2,.5]) {
                draw(t,t/4);
                near(a.rotation.z,-Math.PI*t/2);
                near(driver*a.rotation.z + follower*(b.rotation.z-start),0);
            }
        }
        """)

    def test_swing(self):
        run_scene("""
        for (const length of [1.5,2]) {
            const scene=new T.Scene(), release=-.95;
            const draw=pendulum(T,scene,camera,{length,release});
            const pivot=scene.children.find(c=>c.isGroup);
            const arm=pivot.children.find(c=>c.isGroup);
            const bob=arm.children.find(c=>c.geometry.type==='SphereGeometry');
            const angle=t=>{draw(t);return arm.rotation.z};
            near(angle(0),release);
            for (const t of [.44,1,4.5,.44]) {
                const h=1/480;
                const speed=(angle(t+h)-angle(t-h))/(2*h);
                near(.5*(length*speed)**2,9.81*length*(Math.cos(angle(t))-Math.cos(release)),.0002);
                near(bob.getWorldPosition(new T.Vector3()).distanceTo(pivot.position),length);
            }
            assert(angle(.9)>0);
        }
        """)
