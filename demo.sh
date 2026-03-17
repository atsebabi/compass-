#!/bin/bash
echo "Starting Compass..."
echo ""

# Check for mock mode flag
if [ "$1" = "--mock" ]; then
  echo "Running in MOCK mode (demo-safe)"
  export USE_MOCK=true
else
  echo "Running in LIVE mode"
  export USE_MOCK=false
fi

echo ""
echo "API:      http://localhost:8000"
echo "Docs:     http://localhost:8000/docs"
echo "Health:   http://localhost:8000/"
echo ""
echo "Demo input ready:"
echo '  "I'"'"'m a 34-year-old single mom in San Jose with 2 kids'
echo '   ages 4 and 7. I just lost my warehouse job.'
echo '   My only income is $800/month from gig work."'
echo ""
echo "Press Ctrl+C to stop"
echo "================================"

python main.py
