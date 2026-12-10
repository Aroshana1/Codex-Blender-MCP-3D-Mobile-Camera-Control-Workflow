# Phone camera control for any Blender project

This is an optional workflow for controlling a camera in **your own Blender scene** with an Android phone. It does not depend on the author's `.blend` file, a tower model, or project-specific preparation scripts. The bridge runs on your PC; phone sensors send camera aim and touch controls move the camera.

## What the connection does

```text
Android Chrome (orientation + touch)
  -> Android Wireless debugging / ADB forward
  -> PC loopback HTTP bridge (temporary PIN)
  -> localhost UDP
  -> Blender timer updates PHONE_CAMERA
```

No cloud service or phone app is required. This is camera control, not live viewport streaming or positional tracking: phone tilt changes view direction, while touch buttons move the camera through the Blender scene.

## Code map

| File | Responsibility |
| --- | --- |
| `phone_camera/controller.html` | Mobile UI, device orientation, touch pad, and control messages |
| `phone_camera/server.py` | Loopback-only HTTP endpoint, checks origin and PIN, relays validated controls over UDP |
| `phone_camera/phone_camera_control.py` | Blender panel, creates/uses `PHONE_CAMERA`, receives UDP on Blender's main timer, moves the camera and inserts pose keys |
| `phone_camera/launch_controller.py` | Loads the Blender-side controller from beside the saved `.blend` and starts it |
| `phone_camera/Connect_Android_WiFi.ps1` | Pairs/connects ADB and reverses the phone's localhost port to the PC |

The three runtime layers communicate on localhost: browser HTTP `8765`, Blender bridge UDP `8766`. A random short PIN links the browser session to the active Blender controller. The Blender API is updated from Blender's timer on the main thread, not from the HTTP server thread.

To adapt the controller, change `WALK_HEIGHT` and `MAX_FLIGHT_HEIGHT` near the top of `phone_camera_control.py`. The generated camera's starting position and lens are set in `camera()`. Keep the control payload and validation in `server.py` aligned with fields sent by `controller.html`. Test changes in a separate project copy, and do not bind the bridge to a public network interface.

## Requirements

- A Windows PC and Android phone on the same private Wi-Fi network.
- Blender 5.3 or newer.
- Android Wireless debugging (usually Android 11 or newer) and Chrome.
- Official Android SDK Platform Tools for Windows.

The Android menus can vary by manufacturer and software version. Wireless debugging must be re-enabled after Android disables it.

## Set it up beside a new project

1. In Blender, choose **File → New → General**, then immediately save your own file, for example `my_scene.blend`.
2. Copy the repository's `phone_camera` folder beside that `.blend` file. The expected layout is:

   ```text
   MyProject/
     my_scene.blend
     phone_camera/
       controller.html
       launch_controller.py
       phone_camera_control.py
       server.py
       ...
   ```

3. Download [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools), extract it, and place its `platform-tools` folder inside `phone_camera`. Confirm that `phone_camera/platform-tools/adb.exe` exists. Do not commit the Android binaries or ADB state folder.
4. With your project open in Blender, switch to the **Scripting** workspace. Open and run `phone_camera/launch_controller.py` from the project folder. Alternatively, copy `Open_Phone_Camera.cmd` beside your project and controller folder, then run it with your `.blend` path as its argument; it opens the `.blend` and controller launcher.
5. In the 3D View, press **N**, open the **Phone Camera** tab, and click **Start Phone Camera**. The add-on creates a `PHONE_CAMERA` object and makes it the active scene camera if one is not already present. You can also add your own camera first; the controller will use the named `PHONE_CAMERA` when available.

The new camera starts at a generic location. Move it to a suitable position in your scene before steering. `phone_camera/phone_camera_control.py` exposes `WALK_HEIGHT` and `MAX_FLIGHT_HEIGHT` near the top; change those values for your scene's scale. Save your project after setup. All of the above works in a blank scene; model/environment assets are your choice.

## Pair Android over Wi-Fi

1. Connect the PC and phone to the same private Wi-Fi network. Guest networks sometimes block device-to-device connections.
2. On Android, open **Developer options → Wireless debugging** and turn it on.
3. Choose **Pair device with pairing code** and leave the pairing dialog open.
4. Run `phone_camera/Connect_Android_WiFi.cmd` on the PC. Enter the address and port shown in the pairing dialog, then enter the Android pairing code when ADB asks.
5. Close the pairing dialog. Read the address and port on the main Wireless debugging screen; the connection port is usually different from the pairing port.
6. In the helper, enter the current connection address and port so ADB can connect and forward port 8765.
7. Back in Blender, make sure the Phone Camera panel says the server is running and note its temporary six-digit PIN.
8. Open Chrome on the phone and visit `http://localhost:8765`. Enter the PIN, tap **Connect**, then enable phone aim and recenter.

The Android pairing code and Blender PIN serve different purposes. Keep Blender, the PC bridge, and the Wi-Fi connection active while steering. If Wireless debugging turns itself off or Wi-Fi changes, turn debugging back on and run `Reconnect_Android_WiFi.cmd` with the current connection address and port.

## Controls

- Rotate or roll the phone to aim the camera. **Recenter aim** resets the neutral orientation.
- Drag the movement pad to move sideways and forward/back.
- **Walk** holds the camera at a fixed global scene height; **Fly**, **Rise**, and **Lower** control flight movement.
- Start at a low speed and increase it as needed.
- Position the camera manually in Blender before connecting, or use the movement pad after connecting.
- **STOP** ends movement. Releasing movement controls stops the motion.
- **Key pose** records the camera's current position and rotation at the current Blender timeline frame. Move the timeline and record more poses to build animation keys.

Check the camera view on the PC. Phone tilt provides orientation only; it cannot determine the phone's physical position in the room. The controller does not stream the Blender view to the phone, avoid geometry, follow terrain, or validate real drone flight paths. Solid viewport shading is usually more responsive than rendered shading.

## Troubleshooting

- **The phone page does not load:** check that Blender's panel says the bridge is running, ADB sees the phone, and port forwarding completed. Refresh the page after reconnecting.
- **Connect appears stuck:** use the PIN currently shown in Blender, not an old one. Refresh `http://localhost:8765`, and close any stale controller sessions.
- **Wireless debugging turned off:** re-enable it, then pair again if ADB no longer lists the phone. If it remains paired, use the reconnect helper with the current connection port.
- **Camera does not move:** confirm that the Blender add-on is running, the `PHONE_CAMERA` object is active in the scene, and the displayed PIN was entered correctly.
- **Controller files are missing:** `phone_camera` must sit beside the `.blend` file because the launcher finds its files relative to the saved project folder.

## Privacy and publishing

The bridge binds to the PC's loopback interface and checks the browser origin and temporary PIN. Keep the PC and phone on a trusted network. Do not publish your ADB pairing state, private network details, session PINs, local project files, or rendered footage unless you intend to share them.
