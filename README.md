# 🏠 IoT Agentic AI Demo with LangChain

This demo showcases how to use LangChain to create an intelligent agent that monitors and controls IoT devices in real-time. The system demonstrates the power of combining IoT sensors with AI agents for automated smart home management.

## ✨ Features

### 📡 IoT Device Simulation
- **Environmental Sensors**: Temperature, humidity, and light sensors
- **HVAC Systems**: Heating, ventilation, and air conditioning control
- **Realistic Data Patterns**: Time-based variations and occasional anomalies
- **Multi-device Support**: Multiple rooms and device types

### 🤖 LangChain AI Agent
- **Intelligent Analysis**: Real-time sensor data interpretation
- **Automated Decision Making**: Smart control decisions based on data
- **Energy Optimization**: Efficiency scoring and recommendations
- **Predictive Maintenance**: Device health monitoring and scheduling
- **Anomaly Detection**: Pattern recognition and alert generation

### ⚡ Automated Control
- **Temperature Regulation**: Automatic HVAC control (18-30°C range)
- **Humidity Management**: Dehumidifier/humidifier control (30-70% range)
- **Light Optimization**: Daylight-based brightness adjustments
- **Energy Efficiency**: Continuous optimization for minimal waste

### 📊 Real-time Dashboard
- **Live Sensor Data**: Real-time visualization of all sensor readings
- **Agent Responses**: AI decision-making process display
- **Energy Scoring**: Dynamic efficiency scoring (0-100 scale)
- **Automated Actions**: Real-time control action tracking
- **Anomaly Alerts**: Critical condition notifications

## 🚀 Quick Start

### 1. Setup
```bash
# Clone or download the project
cd agentic-ai-demos

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env_example.txt .env
# Edit .env and add your OpenAI API key
```

### 2. Run the Demo
```bash
# Option 1: Run the main application
python app.py

# Option 2: Run the demo script first
python demo.py
python app.py
```

### 3. Access the Dashboard
Open your browser to `http://localhost:5000` and click "Start Simulation"

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=1000
SIMULATION_SPEED=1.0
DATA_INTERVAL=5
```

### Device Configuration
The system automatically creates 4 simulated devices:
- `env_001`: Environmental sensor (Living Room)
- `env_002`: Environmental sensor (Bedroom)
- `hvac_001`: HVAC system (Living Room)
- `hvac_002`: HVAC system (Bedroom)

## 🧠 How the AI Agent Works

### 1. Data Collection
- IoT devices generate realistic sensor readings every 5 seconds
- Data includes temperature (°C), humidity (%), and light (lux)
- Anomalies are occasionally introduced for testing

### 2. AI Analysis
- LangChain agent receives formatted sensor data
- AI analyzes patterns, detects anomalies, and evaluates conditions
- Agent considers energy efficiency and comfort optimization

### 3. Decision Making
- Agent decides on appropriate control actions
- Considers multiple factors: comfort, energy, safety
- Generates alerts for critical conditions

### 4. Automated Execution
- System automatically applies control actions
- Temperature and humidity adjustments
- Energy optimization measures

### 5. Continuous Monitoring
- Process repeats every 5 seconds
- Real-time dashboard updates
- Historical data tracking

## 📊 Dashboard Features

### Real-time Charts
- Temperature, humidity, and light trends
- Multi-device data visualization
- Time-series analysis

### AI Agent Responses
- Live decision-making process
- Action recommendations
- Confidence scoring

### Energy Efficiency
- Dynamic scoring (0-100)
- Color-coded indicators
- Optimization suggestions

### Automated Actions
- Real-time control actions
- Action reasoning
- Device status updates

## 🎯 Agent Capabilities

### Temperature Management
- **Optimal Range**: 20-24°C for comfort
- **Control Actions**: Heating/cooling activation
- **Energy Optimization**: Efficient temperature settings

### Humidity Control
- **Healthy Range**: 40-60% for health
- **Control Actions**: Humidifier/dehumidifier control
- **Health Benefits**: Mold prevention, comfort

### Light Optimization
- **Daylight Integration**: Time-based adjustments
- **Energy Efficiency**: Optimal brightness levels
- **Comfort**: User-friendly lighting

### Anomaly Detection
- **Pattern Recognition**: Unusual data patterns
- **Alert Generation**: Critical condition notifications
- **Automated Response**: Emergency control actions

### Predictive Maintenance
- **Device Health**: Continuous monitoring
- **Maintenance Scheduling**: Proactive recommendations
- **Performance Optimization**: Efficiency improvements

## 🔍 Energy Scoring System

### Scoring Scale (0-100)
- **🟢 80-100**: Excellent efficiency
- **🟡 60-79**: Good efficiency  
- **🔴 0-59**: Poor efficiency

### Scoring Factors
- Temperature optimization
- Lighting efficiency
- HVAC usage patterns
- Overall energy consumption

## 🛠️ Technical Architecture

### Backend Components
- **Flask**: Web framework
- **Socket.IO**: Real-time communication
- **LangChain**: AI agent framework
- **OpenAI GPT**: Language model

### Frontend Components
- **HTML/CSS/JavaScript**: Dashboard interface
- **Plotly.js**: Data visualization
- **Socket.IO Client**: Real-time updates

### IoT Simulation
- **Sensor Classes**: Realistic data generation
- **Device Management**: Multi-device coordination
- **Control Systems**: Automated responses

## 📈 Use Cases

### Smart Home Management
- Automated temperature control
- Energy efficiency optimization
- Comfort maintenance

### Building Automation
- Multi-room coordination
- Predictive maintenance
- Energy management

### IoT Monitoring
- Real-time data analysis
- Anomaly detection
- Automated responses

### AI Agent Development
- LangChain integration
- Tool-based agents
- Real-time decision making

## 🔧 Customization

### Adding New Sensors
1. Extend `IoTSensor` class
2. Add sensor type to device initialization
3. Update agent analysis tools

### Custom Agent Tools
1. Define new tools in `IoTAgent._setup_tools()`
2. Add tool descriptions and functions
3. Update agent prompt for new capabilities

### Dashboard Modifications
1. Edit `templates/dashboard.html`
2. Add new visualization components
3. Update JavaScript event handlers

## 🐛 Troubleshooting

### Common Issues
- **OpenAI API Key**: Ensure it's set in `.env` file
- **Port Conflicts**: Change port in `app.py` if needed
- **Dependencies**: Run `pip install -r requirements.txt`

### Debug Mode
- Set `debug=True` in `socketio.run()` for detailed logs
- Check browser console for JavaScript errors
- Monitor terminal output for Python errors

## 📚 Learning Resources

### LangChain Documentation
- [LangChain Agents](https://python.langchain.com/docs/modules/agents/)
- [Tool Integration](https://python.langchain.com/docs/modules/tools/)
- [OpenAI Integration](https://python.langchain.com/docs/integrations/llms/openai/)

### IoT Concepts
- [IoT Architecture](https://en.wikipedia.org/wiki/Internet_of_things)
- [Sensor Networks](https://en.wikipedia.org/wiki/Wireless_sensor_network)
- [Smart Home Systems](https://en.wikipedia.org/wiki/Home_automation)

## 🤝 Contributing

Feel free to contribute to this demo by:
- Adding new sensor types
- Implementing additional agent tools
- Enhancing the dashboard
- Improving energy scoring algorithms

## 📄 License

This demo is provided as-is for educational purposes. Feel free to modify and extend it for your own projects.

---

**🎉 Enjoy exploring the future of IoT + Agentic AI!**
