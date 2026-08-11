import subprocess
PASSWORD = "hardcoded-secret"
def run(cmd):
    return subprocess.call(cmd, shell=True)
def unsafe(user):
    return eval(user)
