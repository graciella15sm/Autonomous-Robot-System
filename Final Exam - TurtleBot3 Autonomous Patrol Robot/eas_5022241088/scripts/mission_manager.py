#!/usr/bin/env python3
import actionlib
import rospy
from actionlib_msgs.msg import GoalStatus
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from std_msgs.msg import String
from tf.transformations import quaternion_from_euler

from eas_5022241088.srv import SetPatrolMode, SetPatrolModeRequest, SetPatrolModeResponse


class MissionManager:
    def __init__(self):
        rospy.init_node("mission_manager", anonymous=False)
        self.points = rospy.get_param("~waypoints", [])
        self.home = rospy.get_param("~home_pose", {"name": "HOME", "x": 0.0, "y": 0.0, "yaw": 0.0})
        self.mode = rospy.get_param("~initial_mode", "IDLE")
        self.return_home = rospy.get_param("~return_home", True)

        self.status_pub = rospy.Publisher("/mission_state", String, queue_size=10)
        rospy.Service("/set_patrol_mode", SetPatrolMode, self.handle_mode)

        self.client = actionlib.SimpleActionClient("move_base", MoveBaseAction)
        self.wait_for_move_base = rospy.get_param("~wait_for_move_base", False)
        if self.wait_for_move_base:
            rospy.loginfo("Menunggu action server move_base...")
            self.client.wait_for_server()

    def handle_mode(self, req: SetPatrolModeRequest):
        valid = {"IDLE", "PATROL", "PAUSE", "RETURN_HOME", "STOP"}
        m = req.mode.upper().strip()
        if m not in valid:
            return SetPatrolModeResponse(success=False, message=f"Mode tidak valid: {m}")
        self.mode = m
        if m in {"PAUSE", "STOP"} and self.client.get_state() in {GoalStatus.PENDING, GoalStatus.ACTIVE}:
            self.client.cancel_goal()
        self.status_pub.publish(String(data=self.mode))
        return SetPatrolModeResponse(success=True, message=f"Mode diubah ke {self.mode}")

    def send_pose_goal(self, wp):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = float(wp.get("x", 0.0))
        goal.target_pose.pose.position.y = float(wp.get("y", 0.0))
        goal.target_pose.pose.position.z = 0.0

        yaw = float(wp.get("yaw", 0.0))
        qx, qy, qz, qw = quaternion_from_euler(0.0, 0.0, yaw)
        goal.target_pose.pose.orientation.x = qx
        goal.target_pose.pose.orientation.y = qy
        goal.target_pose.pose.orientation.z = qz
        goal.target_pose.pose.orientation.w = qw

        name = wp.get("name", "WP")
        rospy.loginfo(f"Mengirim goal {name}: ({goal.target_pose.pose.position.x:.2f}, {goal.target_pose.pose.position.y:.2f})")
        self.client.send_goal(goal)
        while not rospy.is_shutdown():
            if self.mode in {"PAUSE", "STOP"}:
                self.client.cancel_goal()
                return False
            state = self.client.get_state()
            if state in {GoalStatus.SUCCEEDED, GoalStatus.ABORTED, GoalStatus.PREEMPTED, GoalStatus.REJECTED, GoalStatus.RECALLED}:
                rospy.loginfo(f"Goal {name} selesai dengan status code={state}")
                return state == GoalStatus.SUCCEEDED
            rospy.sleep(0.2)
        return False

    def run(self):
        rate = rospy.Rate(5)
        while not rospy.is_shutdown():
            self.status_pub.publish(String(data=f"{self.mode} (total_wp={len(self.points)})"))
            if self.mode == "PATROL" and self.client.wait_for_server(timeout=rospy.Duration(1.0)):
                for wp in self.points:
                    if self.mode != "PATROL" or rospy.is_shutdown():
                        break
                    self.send_pose_goal(wp)
                if self.mode == "PATROL" and self.return_home and not rospy.is_shutdown():
                    self.send_pose_goal(self.home)
                if self.mode == "PATROL":
                    self.mode = "IDLE"
            elif self.mode == "RETURN_HOME" and self.client.wait_for_server(timeout=rospy.Duration(1.0)):
                self.send_pose_goal(self.home)
                self.mode = "IDLE"
            rate.sleep()


if __name__ == "__main__":
    try:
        MissionManager().run()
    except rospy.ROSInterruptException:
        pass
