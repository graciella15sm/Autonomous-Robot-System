#!/usr/bin/env python3
import json
import os
import rospy
from nav_msgs.msg import Odometry
from std_msgs.msg import String
from eas_5022241088.msg import ObstacleStatus


class MissionRecorder:
    def __init__(self):
        rospy.init_node("mission_recorder", anonymous=False)
        out_path = rospy.get_param(
            "~log_file",
            "/home/graciella-stephanie/EAS-SRO_Ganjil26-27/docs_stage2/mission_log.jsonl",
        )
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        self.fp = open(out_path, "a", encoding="utf-8")
        self.last_state = ""
        self.last_odom = None

        rospy.Subscriber("/mission_state", String, self.state_cb)
        rospy.Subscriber("/obstacle_status", ObstacleStatus, self.obs_cb)
        rospy.Subscriber("/odom", Odometry, self.odom_cb)
        rospy.on_shutdown(self.close_file)

    def odom_cb(self, msg: Odometry):
        self.last_odom = (
            round(msg.pose.pose.position.x, 3),
            round(msg.pose.pose.position.y, 3),
        )

    def state_cb(self, msg: String):
        if msg.data != self.last_state:
            self.last_state = msg.data
            self.write_entry("mission_state", {"state": msg.data, "odom_xy": self.last_odom})

    def obs_cb(self, msg: ObstacleStatus):
        if msg.obstacle_detected:
            self.write_entry(
                "obstacle_warning",
                {
                    "min_distance": round(msg.min_distance, 3),
                    "angle_deg": round(msg.angle_deg, 1),
                    "zone": msg.zone,
                    "odom_xy": self.last_odom,
                },
            )

    def write_entry(self, event_type, payload):
        rec = {
            "stamp": rospy.Time.now().to_sec(),
            "event": event_type,
            "data": payload,
        }
        self.fp.write(json.dumps(rec) + "\n")
        self.fp.flush()

    def close_file(self):
        if self.fp and not self.fp.closed:
            self.fp.close()

    def run(self):
        rospy.spin()


if __name__ == "__main__":
    try:
        MissionRecorder().run()
    except rospy.ROSInterruptException:
        pass
