import sys
import os
# Add project directory to sys.path
project_home = os.path.dirname(os.path.dirname(__file__))
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from dashboard.app import app as application
