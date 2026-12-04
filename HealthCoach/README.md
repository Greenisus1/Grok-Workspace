# Health Coach

An Xcode 27 project for a health coach on iPhone, iPad, Apple Watch, and Apple Vision Pro. It reads Apple Health (steps, active energy, exercise minutes, sleep, resting heart rate, workouts, and weight) and coaches from those numbers.

Open `HealthCoach.xcodeproj`. On each target, set your Team under Signing & Capabilities.

| Scheme | Where it runs |
| --- | --- |
| HealthCoach | iPhone and iPad. Pick the destination in the Xcode toolbar. iPad uses a two-column layout. |
| HealthCoach Watch | Apple Watch on watchOS 27 |
| HealthCoach Vision | Apple Vision Pro |

The iPhone app embeds the watch app, so an iPhone install can put the coach on a paired watch. Vision Pro is its own app.

Run it on a real device. The simulator usually has no Health samples.

The on-device coach is Apple Intelligence (iOS 26 and visionOS 26). Turn Apple Intelligence on in Settings. If the model is unavailable, the app falls back to short local tips from the same Health numbers.

Apple Watch uses Private Cloud Compute, which Apple added for watchOS 27. iPhone, iPad, and Vision Pro can switch to that cloud model from the Coach screen on OS 27. Private Cloud Compute is a managed entitlement. After Apple assigns it, add this key to `HealthCoach.entitlements`:

```xml
<key>com.apple.developer.private-cloud-compute</key>
<true/>
```

Until then, a cloud request fails and the app shows local tips instead. The on-device coach does not need that key.

This is coaching, not a diagnosis or a treatment plan.
