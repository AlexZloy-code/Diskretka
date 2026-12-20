def verify(clauses, steps):
    db = [set(c) for c in clauses]
    for i, j, p, claim in steps:
        valid = 1 <= i <= len(db) and 1 <= j <= len(db) and p != 0
        if valid:
            a, b = db[i-1], db[j-1]
            valid = (p in a and -p in b and
                     (a - {p}) | (b - {-p}) == set(claim))
        print(len(db)+1, "OK" if valid else "ERROR")
        if not valid:
            return False
        db.append(set(claim))
    return bool(db) and not db[-1]

cnf = [[1,2], [-1,3], [-2,3], [-3]]
steps = [(2,4,3,[-1]), (3,4,3,[-2]),
         (1,5,1,[2]), (7,6,2,[])]
print(verify(cnf, steps))
print(verify(cnf, [(2,4,3,[-2])]))
