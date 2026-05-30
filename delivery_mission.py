#!/usr/bin/env python3
import time
import json
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from std_msgs.msg import Float64MultiArray

def main():
    rclpy.init()
    
    
    navigator = BasicNavigator()
    
   
    navigator.declare_parameter('cmd_vel_topic', '/cmd_vel')
    
    
    tray_node = rclpy.create_node('tray_client')
    tray_pub = tray_node.create_publisher(Float64MultiArray, '/position_controller/commands', 10)

    
    with open('/home/sidharth/robot_ws/src/my_restaurant_bot/config/saved_waypoints.json', 'r') as f:
        locations = json.load(f)

    def control_tray(action):
        msg = Float64MultiArray()
        if action == "extend":
            print("\n[SERVE] Arrived at destination! Extending tray...")
            msg.data = [0.30]
            tray_pub.publish(msg)
            time.sleep(5.0)
        elif action == "retract":
            print("[RETRACT] Food collected! Retracting tray...")
            msg.data = [0.0]
            tray_pub.publish(msg)
            time.sleep(4.0)

    def go_to(label):
        print(f"\n[GOAL] Navigating autonomously to: {label}")
        navigator.clearLocalCostmap()
        navigator.clearGlobalCostmap()
        
        goal_pose = PoseStamped()
        goal_pose.header.frame_id = 'map'
        goal_pose.header.stamp = navigator.get_clock().now().to_msg()
        goal_pose.pose.position.x = locations[label]['x']
        goal_pose.pose.position.y = locations[label]['y']
        goal_pose.pose.orientation.w = 1.0

        navigator.goToPose(goal_pose)
        while not navigator.isTaskComplete():
            pass
        return navigator.getResult() == TaskResult.SUCCEEDED

    print("[WAIT] Waking up Nav2 controllers...")
    navigator.waitUntilNav2Active()

    
    print("[INITIALIZATION] Arming robot map starting anchor position...")
    initial_pose = PoseStamped()
    initial_pose.header.frame_id = 'map'
    initial_pose.header.stamp = navigator.get_clock().now().to_msg()
    initial_pose.pose.position.x = locations['kitchen_home']['x']
    initial_pose.pose.position.y = locations['kitchen_home']['y']
    initial_pose.pose.orientation.w = 1.0
    navigator.setInitialPose(initial_pose)
    
  
    time.sleep(3.0) 

    
    if go_to("kitchen_home"):
        for target in ["table_1", "table_2", "table_3"]:
            if go_to(target):
                control_tray("extend")
                control_tray("retract")
        go_to("kitchen_home")
        print("\n[SUCCESS] All deliveries done. Robot parked.")

    rclpy.shutdown()

if __name__ == '__main__':
    main()
