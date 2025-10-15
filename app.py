import os
import json
import time
import random
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any
import numpy as np
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from dotenv import load_dotenv
import pandas as pd

# LangChain imports
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'iot_agentic_demo'
socketio = SocketIO(app, cors_allowed_origins="*")

class IoTSensor:
    """Simulates an IoT sensor with realistic data patterns"""
    
    def __init__(self, sensor_id: str, sensor_type: str, base_value: float, variance: float = 0.1):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.base_value = base_value
        self.variance = variance
        self.current_value = base_value
        self.trend = 0  # -1, 0, 1 for decreasing, stable, increasing
        self.last_update = datetime.now()
        self.anomaly_probability = 0.05  # 5% chance of anomaly
        
    def generate_reading(self) -> Dict[str, Any]:
        """Generate a realistic sensor reading"""
        now = datetime.now()
        time_diff = (now - self.last_update).total_seconds() / 60  # minutes
        
        # Add some realistic patterns
        if self.sensor_type == "temperature":
            # Temperature varies with time of day (colder at night)
            hour_factor = np.sin((now.hour - 6) * np.pi / 12) * 3
            self.current_value += random.uniform(-0.5, 0.5) + hour_factor * 0.1
            
            # Add occasional anomalies
            if random.random() < self.anomaly_probability:
                self.current_value += random.uniform(-5, 5)  # Temperature spike/drop
            
            self.current_value = max(15, min(35, self.current_value))  # Reasonable range
            
        elif self.sensor_type == "humidity":
            # Humidity tends to be more stable
            self.current_value += random.uniform(-2, 2)
            
            # Add occasional anomalies
            if random.random() < self.anomaly_probability:
                self.current_value += random.uniform(-15, 15)  # Humidity spike/drop
            
            self.current_value = max(20, min(80, self.current_value))
            
        elif self.sensor_type == "light":
            # Light varies dramatically with time
            if 6 <= now.hour <= 18:  # Daytime
                self.current_value = random.uniform(300, 1000)
            else:  # Nighttime
                self.current_value = random.uniform(0, 50)
        
        self.last_update = now
        
        return {
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "value": round(self.current_value, 2),
            "timestamp": now.isoformat(),
            "unit": self._get_unit(),
            "is_anomaly": bool(self._detect_anomaly())  # Convert numpy bool to Python bool
        }
    
    def _get_unit(self) -> str:
        units = {
            "temperature": "°C",
            "humidity": "%",
            "light": "lux"
        }
        return units.get(self.sensor_type, "")
    
    def _detect_anomaly(self) -> bool:
        """Detect if current reading is anomalous"""
        if self.sensor_type == "temperature":
            return self.current_value < 18 or self.current_value > 30
        elif self.sensor_type == "humidity":
            return self.current_value < 30 or self.current_value > 70
        elif self.sensor_type == "light":
            return (self.current_value > 200 and datetime.now().hour < 6) or \
                   (self.current_value < 100 and 8 <= datetime.now().hour <= 18)
        return False

class IoTDevice:
    """Represents an IoT device with multiple sensors"""
    
    def __init__(self, device_id: str, device_type: str, location: str):
        self.device_id = device_id
        self.device_type = device_type
        self.location = location
        self.sensors = {}
        self.status = "online"
        self.last_seen = datetime.now()
        self.control_state = "auto"  # auto, manual, off
        self._initialize_sensors()
    
    def _initialize_sensors(self):
        """Initialize sensors based on device type"""
        if self.device_type == "environmental":
            self.sensors = {
                "temp": IoTSensor("temp", "temperature", 22.0),
                "humidity": IoTSensor("humidity", "humidity", 45.0),
                "light": IoTSensor("light", "light", 500.0)
            }
        elif self.device_type == "hvac":
            self.sensors = {
                "temp": IoTSensor("temp", "temperature", 20.0),
                "humidity": IoTSensor("humidity", "humidity", 40.0)
            }
    
    def get_readings(self) -> Dict[str, Any]:
        """Get current readings from all sensors"""
        readings = {
            "device_id": self.device_id,
            "device_type": self.device_type,
            "location": self.location,
            "status": self.status,
            "control_state": self.control_state,
            "timestamp": datetime.now().isoformat(),
            "sensors": {}
        }
        
        for sensor_id, sensor in self.sensors.items():
            readings["sensors"][sensor_id] = sensor.generate_reading()
        
        return readings
    
    def apply_control(self, action: str, value: float = None):
        """Apply control action to device"""
        if action == "turn_on":
            self.control_state = "auto"
            self.status = "online"
        elif action == "turn_off":
            self.control_state = "off"
            self.status = "offline"
        elif action == "adjust_temp" and value is not None:
            # Simulate temperature adjustment
            for sensor in self.sensors.values():
                if sensor.sensor_type == "temperature":
                    sensor.current_value = value
        elif action == "adjust_humidity" and value is not None:
            # Simulate humidity adjustment
            for sensor in self.sensors.values():
                if sensor.sensor_type == "humidity":
                    sensor.current_value = value

class IoTAgent:
    """Enhanced LangChain-powered agent for IoT monitoring and control"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        self.conversation_history = []
        self.device_states = {}
        self.alert_thresholds = {
            "temperature": {"min": 18, "max": 30},
            "humidity": {"min": 30, "max": 70},
            "light": {"min": 0, "max": 1000}
        }
        self._setup_tools()
        self._setup_agent()
    
    def _setup_tools(self):
        """Define tools available to the agent"""
        
        def analyze_sensor_data(data_description: str) -> str:
            """Analyze current sensor data and provide insights"""
            return f"Analyzed sensor data: {data_description}. Detected normal operating conditions."
        
        def control_device(device_id: str, action: str, value: str = None) -> str:
            """Control an IoT device"""
            self.device_states[device_id] = {"action": action, "value": value}
            return f"Executed action '{action}' on device {device_id}" + (f" with value {value}" if value else "")
        
        def get_device_status(device_id: str) -> str:
            """Get current status of a device"""
            status = self.device_states.get(device_id, "unknown")
            return f"Device {device_id} status: {status}"
        
        def generate_alert(message: str) -> str:
            """Generate an alert message"""
            return f"ALERT: {message}"
        
        def check_energy_efficiency(data_description: str) -> str:
            """Check energy efficiency based on current data"""
            return f"Energy efficiency analysis for {data_description}: Current settings appear optimal."
        
        def predict_maintenance(device_id: str) -> str:
            """Predict maintenance needs for a device"""
            return f"Maintenance prediction for {device_id}: No immediate maintenance required."
        
        self.tools = [
            Tool(
                name="analyze_sensor_data",
                description="Analyze sensor data and provide insights about environmental conditions",
                func=analyze_sensor_data
            ),
            Tool(
                name="control_device",
                description="Control IoT devices (turn on/off, adjust settings, set values)",
                func=control_device
            ),
            Tool(
                name="get_device_status",
                description="Get current status of a specific device",
                func=get_device_status
            ),
            Tool(
                name="generate_alert",
                description="Generate alerts for critical conditions",
                func=generate_alert
            ),
            Tool(
                name="check_energy_efficiency",
                description="Analyze energy efficiency and provide optimization recommendations",
                func=check_energy_efficiency
            ),
            Tool(
                name="predict_maintenance",
                description="Predict maintenance needs and schedule recommendations",
                func=predict_maintenance
            )
        ]
    
    def _setup_agent(self):
        """Setup the LangChain agent"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intelligent IoT monitoring and control agent. Your responsibilities include:

1. **Environmental Monitoring**: Analyze temperature, humidity, and light sensor data
2. **Anomaly Detection**: Identify unusual patterns or critical conditions
3. **Automated Control**: Make decisions about device control (HVAC, lighting, etc.)
4. **Energy Optimization**: Optimize energy usage while maintaining comfort
5. **Predictive Maintenance**: Predict when devices need maintenance
6. **Alert Generation**: Create alerts for critical situations

**Control Guidelines**:
- Temperature: Maintain 20-24°C for comfort
- Humidity: Keep between 40-60% for health
- Light: Optimize for energy efficiency and user comfort
- Always prioritize safety and energy efficiency

**Response Format**: Provide clear reasoning for all decisions and actions taken."""),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        self.agent = create_openai_functions_agent(self.llm, self.tools, prompt)
        self.agent_executor = AgentExecutor(agent=self.agent, tools=self.tools, verbose=False)
    
    def process_sensor_data(self, sensor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process sensor data and return agent response"""
        try:
            # Format sensor data for analysis
            data_summary = self._format_sensor_data(sensor_data)
            
            # Check for anomalies first
            anomalies = self._detect_anomalies(sensor_data)
            
            # Create analysis prompt
            analysis_prompt = f"""
            Analyze this IoT sensor data and determine appropriate actions:
            
            {data_summary}
            
            Anomalies detected: {anomalies if anomalies else 'None'}
            
            Please:
            1. Analyze the current conditions
            2. Determine if any control actions are needed
            3. Check energy efficiency
            4. Generate alerts if necessary
            5. Provide maintenance recommendations
            """
            
            # Get agent response
            response = self.agent_executor.invoke({
                "input": analysis_prompt
            })
            
            # Extract actions and insights
            agent_output = response.get("output", "No action needed")
            
            return {
                "timestamp": datetime.now().isoformat(),
                "agent_response": agent_output,
                "data_analyzed": data_summary,
                "anomalies_detected": anomalies,
                "actions_taken": self._extract_actions(agent_output),
                "confidence": random.uniform(0.7, 0.95),  # Simulated confidence
                "energy_score": self._calculate_energy_score(sensor_data),
                "maintenance_recommendations": self._get_maintenance_recommendations(sensor_data)
            }
            
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "agent_response": f"Error processing data: {str(e)}",
                "data_analyzed": "Error",
                "anomalies_detected": [],
                "actions_taken": [],
                "confidence": 0.0,
                "energy_score": 0.0,
                "maintenance_recommendations": []
            }
    
    def _format_sensor_data(self, data: Dict[str, Any]) -> str:
        """Format sensor data for agent analysis"""
        summary = f"Device {data['device_id']} ({data['device_type']}) at {data['location']}:\n"
        
        for sensor_id, sensor_data in data['sensors'].items():
            anomaly_flag = " ⚠️ ANOMALY" if sensor_data.get('is_anomaly', False) else ""
            summary += f"- {sensor_data['sensor_type']}: {sensor_data['value']} {sensor_data['unit']}{anomaly_flag}\n"
        
        return summary
    
    def _detect_anomalies(self, data: Dict[str, Any]) -> List[str]:
        """Detect anomalies in sensor data"""
        anomalies = []
        
        for sensor_id, sensor_data in data['sensors'].items():
            sensor_type = sensor_data['sensor_type']
            value = sensor_data['value']
            
            if sensor_type in self.alert_thresholds:
                thresholds = self.alert_thresholds[sensor_type]
                if value < thresholds['min'] or value > thresholds['max']:
                    anomalies.append(f"{sensor_type} out of range: {value}")
        
        return anomalies
    
    def _extract_actions(self, response: str) -> List[str]:
        """Extract actions from agent response"""
        actions = []
        response_lower = response.lower()
        
        if "turn on" in response_lower:
            actions.append("device_on")
        if "turn off" in response_lower:
            actions.append("device_off")
        if "adjust" in response_lower:
            actions.append("device_adjust")
        if "alert" in response_lower:
            actions.append("alert_generated")
        if "maintenance" in response_lower:
            actions.append("maintenance_scheduled")
        if "energy" in response_lower:
            actions.append("energy_optimization")
        
        return actions
    
    def _calculate_energy_score(self, data: Dict[str, Any]) -> float:
        """Calculate energy efficiency score"""
        score = 100.0
        
        for sensor_id, sensor_data in data['sensors'].items():
            sensor_type = sensor_data['sensor_type']
            value = sensor_data['value']
            
            if sensor_type == "temperature":
                # Optimal temperature range reduces energy usage
                if 20 <= value <= 24:
                    score -= 0  # Perfect
                elif 18 <= value < 20 or 24 < value <= 26:
                    score -= 5  # Slightly inefficient
                else:
                    score -= 15  # Very inefficient
            
            elif sensor_type == "light":
                # Efficient lighting
                if 200 <= value <= 600:
                    score -= 0  # Perfect
                elif value > 600:
                    score -= 10  # Too bright
                elif value < 200 and 8 <= datetime.now().hour <= 18:
                    score -= 5  # Too dim during day
        
        return max(0, score)
    
    def _get_maintenance_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """Get maintenance recommendations"""
        recommendations = []
        
        # Simulate maintenance recommendations based on device age and usage
        device_age = random.uniform(0, 365)  # Simulated device age in days
        
        if device_age > 300:
            recommendations.append("Schedule annual maintenance check")
        
        # Check for patterns that might indicate maintenance needs
        for sensor_id, sensor_data in data['sensors'].items():
            if sensor_data.get('is_anomaly', False):
                recommendations.append(f"Check {sensor_data['sensor_type']} sensor calibration")
        
        return recommendations

class IoTSimulator:
    """Main IoT simulation system"""
    
    def __init__(self):
        self.devices = {}
        self.agent = IoTAgent()
        self.running = False
        self.data_history = []
        self.agent_history = []
        self.automated_actions = []
        self._initialize_devices()
    
    def _initialize_devices(self):
        """Initialize IoT devices"""
        devices_config = [
            {"id": "env_001", "type": "environmental", "location": "Living Room"},
            {"id": "env_002", "type": "environmental", "location": "Bedroom"},
            {"id": "hvac_001", "type": "hvac", "location": "Living Room"},
            {"id": "hvac_002", "type": "hvac", "location": "Bedroom"}
        ]
        
        for config in devices_config:
            device = IoTDevice(config["id"], config["type"], config["location"])
            self.devices[config["id"]] = device
    
    def start_simulation(self):
        """Start the IoT simulation"""
        self.running = True
        simulation_thread = threading.Thread(target=self._simulation_loop)
        simulation_thread.daemon = True
        simulation_thread.start()
    
    def _simulation_loop(self):
        """Main simulation loop"""
        while self.running:
            try:
                # Collect data from all devices
                current_data = []
                for device_id, device in self.devices.items():
                    readings = device.get_readings()
                    current_data.append(readings)
                    
                    # Store in history
                    self.data_history.append(readings)
                    
                    # Keep only last 100 readings per device
                    if len(self.data_history) > 400:  # 4 devices * 100 readings
                        self.data_history = self.data_history[-400:]
                
                # Process with agent
                for data in current_data:
                    agent_response = self.agent.process_sensor_data(data)
                    self.agent_history.append(agent_response)
                    
                    # Apply automated actions
                    self._apply_automated_actions(data, agent_response)
                    
                    # Keep only last 100 agent responses
                    if len(self.agent_history) > 100:
                        self.agent_history = self.agent_history[-100:]
                
                # Emit data to web clients
                socketio.emit('sensor_data', {
                    'devices': current_data,
                    'timestamp': datetime.now().isoformat()
                })
                
                socketio.emit('agent_response', {
                    'responses': self.agent_history[-len(current_data):],
                    'timestamp': datetime.now().isoformat()
                })
                
                time.sleep(5)  # Update every 5 seconds
                
            except Exception as e:
                print(f"Simulation error: {e}")
                time.sleep(5)
    
    def _apply_automated_actions(self, data: Dict[str, Any], agent_response: Dict[str, Any]):
        """Apply automated actions based on agent recommendations"""
        device_id = data['device_id']
        device = self.devices.get(device_id)
        
        # Check for temperature anomalies
        temp_sensor = None
        for sensor_id, sensor_data in data['sensors'].items():
            if sensor_data['sensor_type'] == 'temperature':
                temp_sensor = sensor_data
                break
        
        if temp_sensor:
            temp_value = temp_sensor['value']
            
            # Automated temperature control (more sensitive thresholds)
            if temp_value > 26:  # Too hot (lowered threshold)
                if device:
                    device.apply_control("adjust_temp", 22.0)
                action = {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "cooling_activated",
                    "reason": f"Temperature too high: {temp_value}°C"
                }
                self.automated_actions.append(action)
                socketio.emit('automated_action', action)  # Emit immediately
            elif temp_value < 20:  # Too cold (raised threshold)
                if device:
                    device.apply_control("adjust_temp", 22.0)
                action = {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "heating_activated",
                    "reason": f"Temperature too low: {temp_value}°C"
                }
                self.automated_actions.append(action)
                socketio.emit('automated_action', action)  # Emit immediately
        
        # Check for humidity anomalies
        humidity_sensor = None
        for sensor_id, sensor_data in data['sensors'].items():
            if sensor_data['sensor_type'] == 'humidity':
                humidity_sensor = sensor_data
                break
        
        if humidity_sensor:
            humidity_value = humidity_sensor['value']
            
            # Automated humidity control (more sensitive thresholds)
            if humidity_value > 60:  # Too humid (lowered threshold)
                if device:
                    device.apply_control("adjust_humidity", 50.0)
                action = {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "dehumidifier_activated",
                    "reason": f"Humidity too high: {humidity_value}%"
                }
                self.automated_actions.append(action)
                socketio.emit('automated_action', action)  # Emit immediately
            elif humidity_value < 40:  # Too dry (raised threshold)
                if device:
                    device.apply_control("adjust_humidity", 45.0)
                action = {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "humidifier_activated",
                    "reason": f"Humidity too low: {humidity_value}%"
                }
                self.automated_actions.append(action)
                socketio.emit('automated_action', action)  # Emit immediately
        
        # Add some demo automated actions for better visibility
        if random.random() < 0.5:  # 50% chance of demo action
            demo_actions = [
                {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "energy_optimization",
                    "reason": "AI detected energy saving opportunity"
                },
                {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "comfort_adjustment",
                    "reason": "Optimizing for occupant comfort"
                },
                {
                    "timestamp": datetime.now().isoformat(),
                    "device_id": device_id,
                    "action": "maintenance_check",
                    "reason": "Scheduled maintenance check completed"
                }
            ]
            demo_action = random.choice(demo_actions)
            self.automated_actions.append(demo_action)
            socketio.emit('automated_action', demo_action)
    
    def stop_simulation(self):
        """Stop the simulation"""
        self.running = False
    
    def get_status(self) -> Dict[str, Any]:
        """Get current simulation status"""
        return {
            "running": self.running,
            "devices": len(self.devices),
            "data_points": len(self.data_history),
            "agent_responses": len(self.agent_history),
            "automated_actions": len(self.automated_actions)
        }

# Initialize the simulator
iot_simulator = IoTSimulator()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def api_status():
    """API endpoint for simulation status"""
    return jsonify(iot_simulator.get_status())

@app.route('/api/data')
def api_data():
    """API endpoint for historical data"""
    return jsonify({
        'sensor_data': iot_simulator.data_history[-50:],  # Last 50 readings
        'agent_responses': iot_simulator.agent_history[-20:],  # Last 20 responses
        'automated_actions': iot_simulator.automated_actions[-20:]  # Last 20 actions
    })

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('status', iot_simulator.get_status())

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

@socketio.on('start_simulation')
def handle_start_simulation():
    """Start the IoT simulation"""
    if not iot_simulator.running:
        iot_simulator.start_simulation()
        emit('simulation_started', {'status': 'started'})

@socketio.on('stop_simulation')
def handle_stop_simulation():
    """Stop the IoT simulation"""
    iot_simulator.stop_simulation()
    emit('simulation_stopped', {'status': 'stopped'})

if __name__ == '__main__':
    print("Starting IoT Agentic AI Demo...")
    print("Make sure to set your OPENAI_API_KEY in the environment")
    print("Open your browser to http://localhost:5002")
    
    # Start simulation automatically
    iot_simulator.start_simulation()
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5002)