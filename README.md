# Deadlock--simulator

An interactive Resource Allocation Graph (RAG) visualizer and analyzer built with Python and Streamlit.

This is our **semester project** for the Operating Systems course, completed as a group.

## Group Members

- Arsalan Nawaz
- Abdul Rehman
- Asfand Yar

## What It Does

- Create processes and resources (with one or more instances each)
- Simulate requests, allocations and releases
- Draw the resource allocation graph (deadlocked processes turn red)
- Detect deadlock using the detection algorithm and cycle detection
- Check whether the system is in a safe state using Banker's safety algorithm
- Suggest recovery by terminating a process, and show whether it fixes the deadlock
- Explain each algorithm step by step on screen

## Built-in Test Scenarios

| Scenario | Result |
|---|---|
| Classic deadlock (2 processes) | Deadlock: P1, P2 (unsafe) |
| Circular wait (3 processes) | Deadlock: P1, P2, P3 (unsafe) |
| Cycle but no deadlock (multiple instances) | No deadlock, safe: P3 → P1 → P2 |
| Safe state | No deadlock, safe: P1 → P2 → P3 |

## How to Run

1. Install Python 3.9 or newer.
2. Install the libraries:

   ```
   pip install streamlit networkx matplotlib pandas
   ```

3. Start the app:

   ```
   streamlit run app.py
   ```

4. Your browser opens the simulator automatically.

## How to Use

1. Use the sidebar to add processes and resources, or load a scenario.
2. Use **Request**, **Allocate** and **Release** to change the graph.
3. Read the results on the right: deadlock detection, recovery options and the Banker's safety check.
4. In the safety table, you can edit each process's Max claim.

## Algorithms

**Deadlock detection**
1. Work = available resources.
2. Find a process whose requests fit in Work.
3. Let it finish and add its allocated resources back to Work.
4. Repeat. Any process that never finishes is deadlocked.

**Banker's safety algorithm**
1. Need = Max − Allocated.
2. Work = available resources, and Finish = false for every process.
3. Find a process with Need ≤ Work, let it finish, and add its allocation back to Work.
4. If every process finishes, the state is safe and the order is the safe sequence.

## Limitations and Future Work

- Only process termination is implemented as a recovery method (resource preemption and rollback are covered in theory only).
- The resource-request check of Banker's algorithm (deadlock avoidance) is not implemented.
- The graph cannot be dragged and rearranged.

## Technologies

Python, Streamlit, NetworkX, Matplotlib, Pandas
