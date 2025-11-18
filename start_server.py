import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Checking dependencies...")
    import fastapi
    import uvicorn
    import pydantic
    print("✓ All dependencies are installed")
    
    print("\nImporting application...")
    from content_library.main import app
    print("✓ Application imported successfully")
    
    print("\n" + "="*50)
    print("Starting server on http://127.0.0.1:8000")
    print("="*50)
    print("\nAPI Documentation: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server\n")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False
    )
    
except ImportError as e:
    print(f"\n❌ Import Error: {e}")
    print("\nPlease install dependencies:")
    print("  pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

