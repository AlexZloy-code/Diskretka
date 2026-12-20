from itertools import product, combinations

def resolve(versions, rules, required):
    # A rule is a predicate on the installed set.
    choices = [[None, *group] for group in versions]
    sets = [{v for v in row if v is not None}
            for row in product(*choices)]
    sets = [s for s in sets if required <= s]
    solutions = [s for s in sets if all(r(s) for r in rules)]
    if solutions:
        n = min(map(len, solutions))
        return [sorted(s) for s in solutions if len(s) == n]
    for k in range(len(rules)+1):
        for ids in combinations(range(len(rules)), k):
            if not any(all(rules[i](s) for i in ids) for s in sets):
                return tuple(i+1 for i in ids)

versions = [('S',), ('B1','B2'), ('I1','I2'), ('P1','P2'), ('T',)]
rules = [
    lambda s: 'S' not in s or bool(s & {'B1','B2'}) and
                             bool(s & {'I1','I2'}),
    lambda s: 'B1' not in s or {'I1','P2'} <= s,
    lambda s: 'B2' not in s or {'I2','P1'} <= s,
    lambda s: not {'I2','P2'} <= s,
    lambda s: 'T' not in s or {'B2','P2'} <= s]
print(resolve(versions, rules, {'S'}))
print(resolve(versions, rules, {'S','T'}))
