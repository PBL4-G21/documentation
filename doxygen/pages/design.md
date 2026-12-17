Design {#design}
======

[TOC]

The UML diagrams are drawn in Astah (`docs/uml/G2-1_UML.asta`) by the UML Designer and
exported as PNG into `docs/uml`. Re-export them there and rebuild the docs to update this page.

# Use cases

\image html UseCase.png "Use cases: who runs the system and what they do" width=90%

# Classes

\image html Class_Overview.png "Class overview" width=100%

StitcherApp (main.py) creates every object and connects them. The two detailed views
below split the classes by job.

\image html Class_ImageBlending.png "Image blending classes" width=100%

\image html Class_VideoPlayback.png "Video playback classes" width=100%

# Showing a picture

\image html Activity_ShowPicture.png "Activity: show a picture" width=70%

\image html Communication_ShowPicture.png "Communication: objects working together to show one picture" width=100%

# Playing a video on two Macs

\image html Activity_PlayVideo.png "Activity: play a video" width=70%

\image html Sequence_VideoSync.png "Sequence: leader and follower keep the same frame" width=100%

The leader sends its position about 10 times a second (stitcher::sync::SyncLeader). The
follower moves its stitcher::clock::PlaybackClock when it is more than 1.5 frames off
(stitcher::sync::SyncFollower). Only positions are sent, so the clocks of the two Macs
do not have to agree.

\image html Deployment.png "Deployment: two Macs, two projectors, one cable" width=90%

# Overlap

Both pictures are the same size, side by side, at the same height:

```
|<------------- w ------------->|
|   left picture                |
            |<------------- w ------------->|
            |   right picture               |
|<--- d --->|<-- o = w - d -->|
```

<div class="ol-eq">
o [cm] = w − d<br/>
o [px] = o [cm] · resX / w<br/>
canvas width [px] = 2 · resX − o [px]
</div>

See stitcher::geometry::Geometry.

# Blend

A projector turns pixel value v (0..1) into light v<sup>γ</sup>. The **light** of the
two projectors has to add up to 1 everywhere in the overlap, so the light ramp r(t) is
chosen first and then turned into a pixel weight:

<div class="ol-eq">
light_left(t) + light_right(t) = 1 &nbsp;<span>t = 0..1 across the overlap</span><br/>
r(t) + r(1 − t) = 1 &nbsp;<span>true for linear r(t) = t and smoothstep r(t) = 3t² − 2t³</span><br/>
weight = r(t)<sup>1/γ</sup>
</div>

With γ = 1 the overlap looks too dark. See stitcher::blend_mask::BlendMask.

# Keystone

Each projector's half is pre-warped with a homography so it lands as a rectangle on the
wall. The blend mask is warped with the picture, so the fade stays in the overlap.
See stitcher::keystone::Keystone and stitcher::keystone_editor::KeystoneEditor.

# Video timing

frame = position × fps, from the clock, so a slow Mac skips frames instead of falling
behind. A follower that is slightly ahead holds its frame instead of seeking back.
See stitcher::player::VideoPlayer.
