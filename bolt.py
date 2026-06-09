bolt_runner.py
import sys, re

def run(code):
    code = code.replace("print", "echo")  # simple token change
    lines = code.splitlines()
    env = {}
    for line in lines:
        if "=" in line:
            name, val = line.split("=")
            env[name.strip()] = eval(val.strip(), env)
        elif line.startswith("echo"):
            expr = line.replace("echo", "", 1)
            print(eval(expr, env))

if __name__ == "__main__":
    file = sys.argv[1] if len(sys.argv) > 1 else None
    if file:
        with open(file) as f:
            run(f.read())
    else:
        print("BoltLang REPL — type code, or Ctrl+C to exit")
        while True:
            try:
                run(input("> "))
            except KeyboardInterrupt:
                break
            except Exception as e:
                print("Error:", e)