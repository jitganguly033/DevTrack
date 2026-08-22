# DevTrack + Code Editor

Developer productivity dashboard built with HTML, CSS, Python, Flask and SQLite.

## Included

- Dashboard
- DSA tracker
- Project tracker
- Coding activity
- Skill progress
- Goals
- Code editor with line numbers
- Static code analysis
- Output console
- Save/load code snippets with SQLite
- Responsive UI

## Run

```powershell
cd DevTrack_CodeEditor
python -m pip install -r requirements.txt
python app.py
```

Open:
http://127.0.0.1:5000

## Safety

The "Run Code" button in this version intentionally does NOT execute arbitrary submitted code on the server. It performs lightweight static checks in the browser. A production code execution service should use an isolated sandbox/container with strict CPU, memory, time and filesystem limits.


## Real Python Output

The Code Editor now sends small Python snippets to a short-lived Python subprocess and returns:
- stdout
- errors
- execution time
- a 3-second timeout
- a small restricted-operation gate

### Security note

This is suitable for a local portfolio/demo application, not an internet-facing code runner. For production, execute untrusted code inside a hardened isolated container/sandbox with no network, restricted filesystem, CPU/memory limits, and a non-privileged user.
