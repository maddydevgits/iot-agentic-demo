#!/usr/bin/env python3
"""
Demo script for IoT Agentic AI Demo
This script demonstrates the key features of the IoT + LangChain integration
"""

import os
import time
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def print_banner():
    """Print demo banner"""
    print("=" * 60)
    print("🏠 IoT AGENTIC AI DEMO WITH LANGCHAIN")
    print("=" * 60)
    print()

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        print("❌ OpenAI API key not found!")
        print("   Please set OPENAI_API_KEY in your .env file")
        return False
    
    print("✅ OpenAI API key configured")
    
    # Check if required packages are installed
    try:
        import langchain
        import flask
        import flask_socketio
        import pandas
        import numpy
        print("✅ Required packages installed")
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    return True

def demo_features():
    """Demonstrate key features"""
    print("\n🚀 DEMO FEATURES:")
    print("-" * 40)
    
    features = [
        "📡 IoT Device Simulation",
        "   • Environmental sensors (temp, humidity, light)",
        "   • HVAC control systems",
        "   • Realistic data patterns with anomalies",
        "",
        "🤖 LangChain AI Agent",
        "   • Intelligent data analysis",
        "   • Automated decision making",
        "   • Energy efficiency optimization",
        "   • Predictive maintenance",
        "",
        "⚡ Automated Control",
        "   • Temperature regulation",
        "   • Humidity management",
        "   • Energy optimization",
        "   • Anomaly response",
        "",
        "📊 Real-time Dashboard",
        "   • Live sensor data visualization",
        "   • Agent response monitoring",
        "   • Energy efficiency scoring",
        "   • Automated action tracking",
        "",
        "🔧 Advanced Capabilities",
        "   • Anomaly detection",
        "   • Maintenance predictions",
        "   • Energy scoring system",
        "   • Multi-device coordination"
    ]
    
    for feature in features:
        print(feature)

def demo_workflow():
    """Demonstrate the workflow"""
    print("\n🔄 DEMO WORKFLOW:")
    print("-" * 40)
    
    workflow = [
        "1. 📡 IoT devices generate realistic sensor data",
        "2. 🤖 LangChain agent analyzes the data",
        "3. 🧠 AI makes intelligent decisions",
        "4. ⚡ Automated actions are executed",
        "5. 📊 Dashboard shows real-time updates",
        "6. 🔄 Process repeats every 5 seconds"
    ]
    
    for step in workflow:
        print(step)
        time.sleep(0.5)

def demo_agent_capabilities():
    """Demonstrate agent capabilities"""
    print("\n🧠 AI AGENT CAPABILITIES:")
    print("-" * 40)
    
    capabilities = [
        "🌡️  Temperature Monitoring",
        "   • Optimal range: 20-24°C",
        "   • Automatic HVAC control",
        "   • Energy efficiency optimization",
        "",
        "💧 Humidity Management",
        "   • Healthy range: 40-60%",
        "   • Automatic humidifier/dehumidifier control",
        "   • Mold prevention",
        "",
        "💡 Light Optimization",
        "   • Daylight-based adjustments",
        "   • Energy-efficient lighting",
        "   • Comfort optimization",
        "",
        "⚠️  Anomaly Detection",
        "   • Real-time pattern analysis",
        "   • Critical condition alerts",
        "   • Automated response triggers",
        "",
        "🔧 Predictive Maintenance",
        "   • Device health monitoring",
        "   • Maintenance scheduling",
        "   • Performance optimization"
    ]
    
    for capability in capabilities:
        print(capability)

def demo_energy_scoring():
    """Demonstrate energy scoring system"""
    print("\n⚡ ENERGY EFFICIENCY SCORING:")
    print("-" * 40)
    
    scoring_info = [
        "📊 Scoring System (0-100 points):",
        "",
        "🟢 80-100: Excellent efficiency",
        "   • Optimal temperature settings",
        "   • Efficient lighting",
        "   • Minimal energy waste",
        "",
        "🟡 60-79: Good efficiency",
        "   • Slightly suboptimal settings",
        "   • Minor energy waste",
        "   • Room for improvement",
        "",
        "🔴 0-59: Poor efficiency",
        "   • Significant energy waste",
        "   • Suboptimal settings",
        "   • Immediate attention needed",
        "",
        "🎯 Factors Considered:",
        "   • Temperature optimization",
        "   • Lighting efficiency",
        "   • HVAC usage patterns",
        "   • Overall energy consumption"
    ]
    
    for info in scoring_info:
        print(info)

def demo_automation_examples():
    """Show automation examples"""
    print("\n🤖 AUTOMATION EXAMPLES:")
    print("-" * 40)
    
    examples = [
        "🌡️  Temperature Control:",
        "   • Too hot (>28°C) → Cooling activated",
        "   • Too cold (<18°C) → Heating activated",
        "   • Optimal range → No action needed",
        "",
        "💧 Humidity Control:",
        "   • Too humid (>65%) → Dehumidifier activated",
        "   • Too dry (<35%) → Humidifier activated",
        "   • Healthy range → No action needed",
        "",
        "💡 Light Control:",
        "   • Daytime + low light → Brightness increased",
        "   • Nighttime + high light → Brightness decreased",
        "   • Optimal levels → No action needed",
        "",
        "⚠️  Anomaly Response:",
        "   • Sensor malfunction → Alert generated",
        "   • Critical values → Emergency response",
        "   • Pattern deviation → Investigation triggered"
    ]
    
    for example in examples:
        print(example)

def run_demo():
    """Run the complete demo"""
    print_banner()
    
    if not check_requirements():
        print("\n❌ Requirements not met. Please fix the issues above.")
        return
    
    print("\n✅ All requirements met!")
    
    demo_features()
    demo_workflow()
    demo_agent_capabilities()
    demo_energy_scoring()
    demo_automation_examples()
    
    print("\n" + "=" * 60)
    print("🎉 DEMO COMPLETE!")
    print("=" * 60)
    print("\n📋 Next Steps:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Click 'Start Simulation'")
    print("4. Watch the AI agent in action!")
    print("\n💡 The demo will run automatically and show:")
    print("   • Real-time sensor data")
    print("   • AI agent analysis")
    print("   • Automated control actions")
    print("   • Energy efficiency scoring")
    print("\n🚀 Enjoy exploring IoT + Agentic AI!")

if __name__ == "__main__":
    run_demo()
