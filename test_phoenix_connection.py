#!/usr/bin/env python3
"""
Phoenix Connection Test Script
==============================

This script tests the Phoenix Cloud connection and tracing setup
for the Agentic Article Writer application.
"""

import os
import sys

# Environment variables are already loaded by the shell script
# No need to load dotenv here

def test_environment_variables():
    """Test if required environment variables are set"""
    print("🔍 Testing Environment Variables...")
    
    required_vars = [
        'PHOENIX_API_KEY',
        'PHOENIX_PROJECT_NAME', 
        'PHOENIX_COLLECTOR_ENDPOINT'
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {value[:20]}..." if len(value) > 20 else f"✅ {var}: {value}")
        else:
            print(f"❌ {var}: Not set")
            missing_vars.append(var)
    
    return len(missing_vars) == 0

def test_phoenix_imports():
    """Test if Phoenix and OpenTelemetry imports work"""
    print("\n🔍 Testing Phoenix Imports...")
    
    try:
        from phoenix.otel import register
        print("✅ phoenix.otel.register: Import successful")
    except ImportError as e:
        print(f"❌ phoenix.otel.register: Import failed - {e}")
        return False
    
    try:
        from openinference.instrumentation.crewai import CrewAIInstrumentor
        print("✅ CrewAIInstrumentor: Import successful")
    except ImportError as e:
        print(f"❌ CrewAIInstrumentor: Import failed - {e}")
        return False
    
    return True

def test_phoenix_registration():
    """Test Phoenix tracer registration"""
    print("\n🔍 Testing Phoenix Registration...")
    
    try:
        from phoenix.otel import register
        
        # Test registration with minimal config
        tracer_provider = register(
            project_name="test_project",
            auto_instrument=True,
            endpoint="http://localhost:4317",  # Use localhost for testing
            set_global_tracer_provider=False  # Don't set as global for testing
        )
        
        print("✅ Phoenix registration: Successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Phoenix registration: Failed - {e}")
        return False

def test_crewai_instrumentation():
    """Test CrewAI instrumentation setup"""
    print("\n🔍 Testing CrewAI Instrumentation...")
    
    try:
        from openinference.instrumentation.crewai import CrewAIInstrumentor
        
        # Test instrumentation creation
        instrumentor = CrewAIInstrumentor()
        print("✅ CrewAIInstrumentor creation: Successful")
        
        return True
        
    except Exception as e:
        print(f"❌ CrewAI instrumentation: Failed - {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Phoenix Connection Test Suite")
    print("=" * 40)
    
    # Test environment variables
    env_ok = test_environment_variables()
    
    # Test imports
    imports_ok = test_phoenix_imports()
    
    # Test Phoenix registration (only if imports work)
    registration_ok = False
    if imports_ok:
        registration_ok = test_phoenix_registration()
    
    # Test CrewAI instrumentation (only if imports work)
    instrumentation_ok = False
    if imports_ok:
        instrumentation_ok = test_crewai_instrumentation()
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 Test Results Summary")
    print("=" * 40)
    
    print(f"Environment Variables: {'✅ PASS' if env_ok else '❌ FAIL'}")
    print(f"Phoenix Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Phoenix Registration: {'✅ PASS' if registration_ok else '❌ FAIL'}")
    print(f"CrewAI Instrumentation: {'✅ PASS' if instrumentation_ok else '❌ FAIL'}")
    
    # Overall status
    all_tests_passed = env_ok and imports_ok and registration_ok and instrumentation_ok
    
    if all_tests_passed:
        print("\n🎉 All tests passed! Phoenix tracing is ready to use.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
