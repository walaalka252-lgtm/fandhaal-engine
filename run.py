#!/usr/bin/env python3
"""Hal-abuur Sky Motion Reel engine. Usage: python3 run.py doctor | auto VIDEO SRT | els | check plan.json | stills plan.json | render plan.json -o out.mp4"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sky.__main__ import main
sys.exit(main())
