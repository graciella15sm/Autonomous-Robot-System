#!/usr/bin/env python3
import math
import rospy
from sensor_msgs.msg import LaserScan
from eas_5022241088.msg import ObstacleStatus


class SafetyMonitor:
    def __init__(self):
        rospy.init_node("safety_monitor", anonymous=False)
        self.warn_dist = rospy.get_param("~warn_dist", 0.45)
        self.pub = rospy.Publisher("/obstacle_status", ObstacleStatus, queue_size=10)
        rospy.Subscriber("/scan", LaserScan, self.scan_cb)

    def scan_cb(self, msg: LaserScan):
        best_dist = float("inf")
        best_angle = 0.0
        for i, r in enumerate(msg.ranges):
            if math.isfinite(r) and msg.range_min <= r <= msg.range_max and r > 0.01:
                if r < best_dist:
                    best_dist = r
                    best_angle = msg.angle_min + i * msg.angle_increment

        out = ObstacleStatus()
        if math.isfinite(best_dist):
            out.min_distance = best_dist
            out.angle_rad = best_angle
            out.angle_deg = math.degrees(best_angle)
            out.obstacle_detected = best_dist < self.warn_dist
            deg = out.angle_deg
            if -30.0 <= deg <= 30.0:
                out.zone = "FRONT"
            elif 30.0 < deg <= 120.0:
                out.zone = "LEFT"
            elif -120.0 <= deg < -30.0:
                out.zone = "RIGHT"
            else:
                out.zone = "REAR"
        else:
            out.min_distance = -1.0
            out.angle_rad = 0.0
            out.angle_deg = 0.0
            out.obstacle_detected = False
            out.zone = "NONE"

        self.pub.publish(out)

    def run(self):
        rospy.spin()


if __name__ == "__main__":
    try:
        SafetyMonitor().run()
    except rospy.ROSInterruptException:
        pass
