"""Движок тождеств над множествами (задача А).
Множество = битовая маска (int) над универсумом {u0..u_{n-1}}."""
import itertools, time


class Universe:
    def __init__(self, n): self.n = n; self.full = (1 << n) - 1
    def union(self, a, b): return a | b
    def inter(self, a, b): return a & b
    def diff(self, a, b):  return a & ~b
    def sym(self, a, b):   return a ^ b
    def comp(self, a):     return self.full & ~a
    def subset(self, a, b): return a & ~b == 0
    def card(self, a):     return bin(a).count("1")
    def power(self, a):
        # все подмаски маски a (стандартный перебор подмасок)
        res, s = [], a
        while True:
            res.append(s)
            if s == 0: break
            s = (s - 1) & a
        return res
    def show(self, a):
        return "{" + ", ".join(f"u{i+1}" for i in range(self.n) if a >> i & 1) + "}"


# ---------- парсер (рекурсивный спуск) ----------
# грамматика: expr := term (('|'|'&'|'-'|'^') term)*  (левоассоциативно, один приоритет)
#             term := '~' term | VAR | '(' expr ')'
# символы: | объединение, & пересечение, - разность, ^ симм. разность, ~ дополнение
class ParseError(Exception): pass
OPS = "|&-^"
def tokenize(s):
    toks = []
    for i, ch in enumerate(s):
        if ch.isspace(): continue
        if ch.isalpha(): toks.append(("VAR", ch, i))
        elif ch in OPS + "~()": toks.append((ch, ch, i))
        else: raise ParseError(f"неизвестный символ {ch!r} в позиции {i}")
    return toks
def parse(s):
    toks, pos = tokenize(s), 0
    def peek(): return toks[pos] if pos < len(toks) else ("END", "", len(s))
    def eat(kind):
        nonlocal pos
        t = peek()
        if t[0] != kind: raise ParseError(f"ожидалось {kind!r}, найдено {t[1] or 'конец'} в позиции {t[2]}")
        pos += 1; return t
    def term():
        nonlocal pos
        t = peek()
        if t[0] == "~": pos += 1; return ("~", term())
        if t[0] == "VAR": pos += 1; return ("var", t[1])
        if t[0] == "(":
            pos += 1; e = expr(); eat(")"); return e
        raise ParseError(f"ожидался операнд, найдено {t[1] or 'конец'} в позиции {t[2]}")
    def expr():
        nonlocal pos
        e = term()
        while peek()[0] in OPS:
            op = peek()[0]; pos += 1; e = (op, e, term())
        return e
    tree = expr()
    if pos != len(toks):
        t = peek(); raise ParseError(f"лишний символ {t[1]!r} в позиции {t[2]}")
    return tree
def variables(t, acc=None):
    acc = set() if acc is None else acc
    if t[0] == "var": acc.add(t[1])
    else:
        for c in t[1:]: variables(c, acc)
    return acc
def ev(t, env, U):
    k = t[0]
    if k == "var": return env[t[1]]
    if k == "~": return U.comp(ev(t[1], env, U))
    a, b = ev(t[1], env, U), ev(t[2], env, U)
    return {"|": U.union, "&": U.inter, "-": U.diff, "^": U.sym}[k](a, b)


def check_bruteforce(lhs, rhs, n):
    L, R = parse(lhs), parse(rhs)
    vs = sorted(variables(L) | variables(R)); U = Universe(n); cnt = 0
    for vals in itertools.product(range(1 << n), repeat=len(vs)):
        env = dict(zip(vs, vals)); cnt += 1
        if ev(L, env, U) != ev(R, env, U):
            return False, {v: U.show(x) for v, x in env.items()}, cnt
    return True, None, cnt


def check_fast(lhs, rhs):
    """Операции поэлементны => достаточно универсума из 1 элемента: 2^k присваиваний."""
    return check_bruteforce(lhs, rhs, 1)


# ---------- Блок запуска ----------
def main():
    print("Движок проверки тождеств над множествами.")
    print("Операции: | (объединение), & (пересечение), - (разность), ^ (симм. разность), ~ (дополнение)")
    print("Введите тождество со знаком '=' (например: ~(A | B) = ~A & ~B)")
    print("Для выхода введите 'exit' или нажмите Enter на пустой строке.\n")

    while True:
        try:
            line = input(">>> ").strip()
            if not line or line.lower() in ("exit", "quit", "выход"):
                break

            if "=" not in line:
                print("Ошибка: нужно ввести равенство двух выражений через знак '=' (например, A|B = B|A).\n")
                continue

            parts = line.split("=")
            if len(parts) != 2:
                print("Ошибка: в выражении должен быть ровно один знак '='.\n")
                continue

            lhs, rhs = parts[0].strip(), parts[1].strip()
            is_valid, counterexample, checks = check_fast(lhs, rhs)

            if is_valid:
                print(f"✅ ВЕРНО! Тождество выполняется (проверено комбинаций: {checks}).\n")
            else:
                print(f"❌ НЕВЕРНО! Найдено контрпример-присваивание (на шаге {checks}):")
                for var, val in counterexample.items():
                    print(f"   {var} = {val}")
                print()

        except ParseError as e:
            print(f"Ошибка синтаксиса: {e}\n")
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break

if __name__ == "__main__":
    main()