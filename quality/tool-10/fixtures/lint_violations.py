import os, sys
def bad():
  x=1
  try:
    eval(input())
  except:
    pass
  return x
