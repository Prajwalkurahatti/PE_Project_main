import serial
import time
import sys

def test_com12():
    print("Testing COM12 connection...")
    
    try:
        # Try to open the port
        print("Attempting to open COM12...")
        ser = serial.Serial('COM12', 115200, timeout=1)
        print("✓ Successfully opened COM12")
        
        # Test communication
        print("Testing communication...")
        ser.write(b'test\n')
        time.sleep(0.5)
        
        response = ser.readline()
        print(f"Response: {response}")
        
        # Clean close
        ser.close()
        print("✓ Port closed successfully")
        print("\nCOM12 is working properly! You can now run your Flask app.")
        return True
        
    except serial.SerialException as e:
        print(f"✗ Serial Error: {e}")
        if "PermissionError" in str(e):
            print("\nTroubleshooting steps:")
            print("1. Close Arduino IDE if open")
            print("2. Close any Serial Monitor applications")
            print("3. Run this script as Administrator")
            print("4. Unplug and replug the Arduino")
            print("5. Try restarting your computer")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("COM12 Connection Diagnostic Tool")
    print("=" * 40)
    
    success = test_com12()
    
    if success:
        print("\n" + "=" * 40)
        print("✓ COM12 is ready for your Flask application!")
    else:
        print("\n" + "=" * 40)
        print("✗ Fix the issues above before running your Flask app")
    
    input("\nPress Enter to exit...")