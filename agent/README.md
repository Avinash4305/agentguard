# Test agent
Sends scripted requests to the backend (port 8080) and checks the decisions. Standard library only.
  python agent/run_scenarios.py            all test cases
  python agent/run_scenarios.py --demo     the 4 demo scenarios
  python agent/run_scenarios.py --reset    clear the audit log first
Output: console table + agent/test_results.md
Mac: python3 agent/run_scenarios.py