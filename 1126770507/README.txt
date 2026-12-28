Export from PhoneVIO.

The recording as the app stored it:
rgb.mp4            the video
odometry.csv       per frame: time [s], ARKit pose, focal lengths and principal point [px]
camera_matrix.csv  the intrinsics of the last frame
imu.csv            time [s], accelerometer [g, Core Motion's sign], gyro [rad/s]
guidance.csv, camera.csv   what the app showed and how the camera was set
phone_vio          the phone's result as stored (first camera frame, time in ns)
preroll/000, ...   what the camera and IMU saw before the record button, oldest first, in pieces of 5 s:
                   rgb.mp4 smaller than the camera image (the size the passes track at), odometry.csv with the
                   camera's own intrinsics (scale them by the video's height over the camera's), imu.csv.
                   The results start at the record button all the same.
