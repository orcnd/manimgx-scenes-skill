---
type: llm
focus: trace
weight: 1
---

The scene class subclasses ThreeDScene, uses ThreeDAxes and a Surface whose function computes sin(x)*cos(y) (in either u,v or x,y naming), and the camera moves over time via begin_ambient_camera_rotation, move_camera with a changing theta, or equivalent.
