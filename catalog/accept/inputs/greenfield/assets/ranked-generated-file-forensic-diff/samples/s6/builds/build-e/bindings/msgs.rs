// msgbind 0.9.1 output -- do not edit
#![allow(non_snake_case)]
use std::os::raw::c_char;

#[repr(C)]
pub struct BatteryState {
    pub stamp: i64,
    pub voltage: f32,
    pub current: f32,
    pub charge_pct: f32,
    pub cell_temp_max_c: f32,
    pub status: PowerSupplyStatus,
}

#[repr(C)]
pub struct CameraInfo {
    pub stamp: i64,
    pub width: u32,
    pub height: u32,
    pub fx: f64,
    pub fy: f64,
    pub cx: f64,
    pub cy: f64,
}

#[repr(C)]
pub struct ChargerDock {
    pub dock_id: u16,
    pub x_m: f64,
    pub y_m: f64,
    pub occupied: bool,
}

#[repr(C)]
pub struct EStopStatus {
    pub stamp: i64,
    pub engaged: bool,
    pub source: Source,
}

#[repr(C)]
pub struct FaultReport {
    pub stamp: i64,
    pub code: u32,
    pub severity: Severity,
    pub text: *const c_char,
}

#[repr(C)]
pub struct GripperCommand {
    pub stamp: i64,
    pub width_mm: f32,
    pub force_n: f32,
}

#[repr(C)]
pub struct GripperState {
    pub stamp: i64,
    pub width_mm: f32,
    pub mode: Mode,
    pub object_held: bool,
}

#[repr(C)]
pub struct HeartBeat {
    pub stamp: i64,
    pub node_id: u16,
    pub uptime_s: u32,
}

#[repr(C)]
pub struct ImuSample {
    pub stamp: i64,
    pub accel_x: f32,
    pub accel_y: f32,
    pub accel_z: f32,
    pub gyro_x: f32,
    pub gyro_y: f32,
    pub gyro_z: f32,
}

#[repr(C)]
pub struct JointCommand {
    pub stamp: i64,
    pub joint_id: u8,
    pub target_rad: f64,
    pub max_velocity_rps: f64,
}

#[repr(C)]
pub struct JointState {
    pub stamp: i64,
    pub position_rad: f64,
    pub velocity_rps: f64,
    pub effort_nm: f64,
    pub joint_id: u8,
}

#[repr(C)]
pub struct LidarScanHeader {
    pub stamp: i64,
    pub angle_min_rad: f32,
    pub angle_max_rad: f32,
    pub range_count: u32,
}

#[repr(C)]
pub struct LogEvent {
    pub stamp: i64,
    pub node_id: u16,
    pub text: *const c_char,
}

#[repr(C)]
pub struct MissionStatus {
    pub stamp: i64,
    pub mission_id: *const c_char,
    pub state: State,
    pub progress_pct: f32,
}

#[repr(C)]
pub struct MotorDiagnostics {
    pub stamp: i64,
    pub joint_id: u8,
    pub winding_temp_c: f32,
    pub bus_voltage: f32,
    pub error_code: u32,
}

#[repr(C)]
pub struct NavGoal {
    pub goal_id: *const c_char,
    pub x_m: f64,
    pub y_m: f64,
    pub theta_rad: f64,
}

#[repr(C)]
pub struct ObstacleTrack {
    pub track_id: u32,
    pub x_m: f32,
    pub y_m: f32,
    pub radius_m: f32,
    pub confidence: f32,
}

#[repr(C)]
pub struct ParamUpdate {
    pub name: *const c_char,
    pub value: f64,
    pub persist: bool,
}

#[repr(C)]
pub struct PathSegment {
    pub seq: u32,
    pub x0_m: f64,
    pub y0_m: f64,
    pub x1_m: f64,
    pub y1_m: f64,
}

#[repr(C)]
pub struct Pose2D {
    pub x_m: f64,
    pub y_m: f64,
    pub theta_rad: f64,
}

#[repr(C)]
pub struct SafetyZone {
    pub zone_id: u16,
    pub radius_m: f32,
    pub speed_limit_mps: f32,
}

#[repr(C)]
pub struct TemperatureReading {
    pub stamp: i64,
    pub sensor_id: u16,
    pub celsius: f32,
}

#[repr(C)]
pub struct Twist2D {
    pub vx_mps: f64,
    pub vy_mps: f64,
    pub wz_rps: f64,
}

#[repr(C)]
pub struct WheelOdometry {
    pub stamp: i64,
    pub left_ticks: i64,
    pub right_ticks: i64,
    pub dt_s: f32,
}
