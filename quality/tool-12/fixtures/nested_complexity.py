def nested(x):
    s = 0
    for i in range(x):
        for j in range(x):
            if i == j:
                if i % 2 == 0:
                    s += i
                else:
                    s -= j
            elif i > j:
                s += 1
            else:
                s -= 1
    return s
