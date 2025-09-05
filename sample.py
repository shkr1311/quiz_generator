# exam_prep_system.py
import streamlit as st
import random
from typing import Dict, List, Callable, Tuple
import math
import numpy as np

# ------------------------------
# Streamlit Config
# ------------------------------
st.set_page_config(page_title="Class 10 Maths - Topic-wise Quiz", page_icon="🧮", layout="wide")

# ------------------------------
# Utility helpers
# ------------------------------
def mcq_options(correct, distractors, shuffle=True):
    """Return options list and index of correct answer."""
    pool = [correct] + distractors
    # Ensure unique options as strings
    pool = [str(x) for x in pool]
    pool = list(dict.fromkeys(pool))  # dedupe keep order
    if len(pool) < 4:
        # pad with plausible noise
        while len(pool) < 4:
            jitter = random.choice([-3,-2,-1,1,2,3]) if isinstance(correct, (int, float)) else ""
            pool.append(str(correct) + str(jitter))
        pool = pool[:4]
    if shuffle:
        correct_str = str(correct)
        random.shuffle(pool)
        correct_idx = pool.index(correct_str)
        return pool, correct_idx
    else:
        return pool, 0

def fmt_pct(x):
    return f"{round(x,2)}%"

def rnd_int(a,b):
    return random.randint(a,b)

def rnd_choice(seq):
    return random.choice(seq)

def gcd(a,b):
    while b: a,b=b,a%b
    return abs(a)

def nice_fraction(numer, denom):
    g = gcd(numer, denom)
    numer//=g; denom//=g
    if denom==1: return f"{numer}"
    return f"{numer}/{denom}"

def two_dp(x): return round(x,2)

def approx_equal(a,b,eps=1e-6): return abs(a-b)<eps

# ------------------------------
# Topic Generators (return list[dict])
# Each question dict: {question, options, correct, explanation, difficulty}
# ------------------------------

def gen_gst(n=20) -> List[Dict]:
    qs=[]
    for _ in range(n):
        list_price = rnd_int(500, 5000)
        discount = rnd_choice([5,7.5,10,12,15,20])
        sgst = rnd_choice([2.5,6,9])
        cgst = sgst
        discounted = list_price*(1-discount/100)
        final_price = discounted*(1+(sgst+cgst)/100)
        final_price_r = round(final_price,2)
        q = f"A product has list price ₹{list_price}. Discount {discount}%. SGST {sgst}% and CGST {cgst}%. What is the final price paid by the consumer?"
        distract = [
            round(list_price*(1+(sgst+cgst)/100),2),
            round(discounted,2),
            round(list_price*(1-discount/100)*(1+sgst/100),2)
        ]
        options, idx = mcq_options(final_price_r, distract)
        exp = (f"Discounted price = {list_price}×(1-{discount}/100) = ₹{round(discounted,2)}. "
               f"GST total = {sgst}%+{cgst}% = {sgst+cgst}%. Final = {round(discounted,2)}×(1+{sgst+cgst}/100) = ₹{final_price_r}.")
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_banking_rd(n=20) -> List[Dict]:
    # RD maturity: M = P*n + P*(n*(n+1)/2) * (r/12)/100
    qs=[]
    for _ in range(n):
        P = rnd_int(200, 2000)  # monthly deposit
        n = rnd_choice([12, 24, 36])
        r = rnd_choice([5, 6.5, 7, 7.5, 8])
        M = P*n + P*(n*(n+1)/2) * ((r/12)/100)
        M_r = round(M,2)
        q = f"A Recurring Deposit of ₹{P} per month is made for {n} months at {r}% p.a. simple interest. What is the maturity value?"
        distract = [
            round(P*n,2),
            round(P*n*(1 + (r*n)/(12*100)),2),
            round(M_r*(1 - rnd_choice([0.02,0.03,0.05])),2)
        ]
        options, idx = mcq_options(M_r, distract)
        exp = (f"M = P·n + P·[n(n+1)/2]·(r/12)/100 = {P}·{n} + {P}·[{n}({n}+1)/2]·({r}/12)/100 = ₹{M_r}.")
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_shares_dividends(n=20) -> List[Dict]:
    qs=[]
    for _ in range(n):
        FV = rnd_choice([10, 100])
        rate = rnd_choice([6,8,10,12,15])
        nos = rnd_int(20, 300)
        mv = rnd_choice([FV-2, FV, FV+5, FV+10, FV+20]) if FV==100 else rnd_choice([8,10,12,15])
        income = nos*FV*rate/100
        invest = nos*mv
        ret = (income/invest)*100
        which = rnd_choice(["income","return"])
        if which=="income":
            q = f"{nos} shares of face value ₹{FV} each give a dividend of {rate}% when market value is ₹{mv}. What is the annual income?"
            ans = round(income,2)
            distract=[round(invest,2), round(income*0.9,2), round(income*1.1,2)]
            exp=f"Income = number of shares × rate × FV /100 = {nos}×{rate}×{FV}/100 = ₹{ans}."
        else:
            q = f"An investor buys {nos} shares at market value ₹{mv} (FV ₹{FV}) with {rate}% dividend. What is the return on investment?"
            ans = round(ret,2)
            distract=[round(ret*0.8,2), round(ret*1.2,2), round(rate,2)]
            exp=(f"Income = {nos}×{FV}×{rate}/100. Investment = {nos}×{mv}. Return% = Income/Investment×100 = {round(ret,2)}%.")
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_linear_inequations(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        a=rnd_int(1,12)*rnd_choice([1,-1])
        b=rnd_int(-20,20)
        c=rnd_int(-10,30)
        sign=rnd_choice(["<",">","≤","≥"])
        # Solve a x + b ? c
        # Move: ax ? c - b ; divide by a, flip inequality if a<0
        rhs=c-b
        if a<0:
            # flip
            flip_map={"<":">",">":"<","≤":"≥","≥":"≤"}
            s2=flip_map[sign]
        else:
            s2=sign
        val = rhs/a
        q=f"Solve the inequality: {a}x + {b} {sign} {c}. Write solution set in R."
        if s2 in ("<","≤"):
            descr=f"x {s2} {two_dp(val)}"
            distract=[f"x > {two_dp(val)}", f"x ≥ {two_dp(val)}", f"x = {two_dp(val)}"]
        else:
            descr=f"x {s2} {two_dp(val)}"
            distract=[f"x < {two_dp(val)}", f"x ≤ {two_dp(val)}", f"x = {two_dp(val)}"]
        options, idx = mcq_options(descr, distract)
        exp=(f"{a}x {sign} {c-b} ⇒ x {s2} {rhs}/{a} = {two_dp(val)} (inequality flips when dividing by negative).")
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_quadratic_eq(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        r1=rnd_int(-8,8); r2=rnd_int(-8,8)
        while r2==r1: r2=rnd_int(-8,8)
        a=rnd_choice([1,1,1,2,3])  # mostly monic
        b = -a*(r1+r2)
        c = a*r1*r2
        qtype=rnd_choice(["nature","solve"])
        if qtype=="nature":
            D=b*b - 4*a*c
            if D>0: nature="Two distinct real roots"
            elif D==0: nature="Two equal real roots"
            else: nature="No real roots"
            q=f"Consider {a}x² + {b}x + {c} = 0. What is the nature of its roots?"
            distracts=[d for d in ["Two equal real roots","Two distinct real roots","No real roots"] if d!=nature]
            options, idx = mcq_options(nature, distracts)
            exp=f"Discriminant Δ=b²-4ac = {b*b} - 4×{a}×{c} = {b*b - 4*a*c}. Nature from sign of Δ."
        else:
            # Solve using formula
            D=b*b - 4*a*c
            if D<0:
                # regenerate to avoid complex for class 10
                r1, r2 = rnd_int(-8,8), rnd_int(-8,8)
                while r2==r1: r2=rnd_int(-8,8)
                a=1; b=-(r1+r2); c=r1*r2; D=b*b-4*a*c
            root1 = (-b + math.sqrt(D))/(2*a)
            root2 = (-b - math.sqrt(D))/(2*a)
            ans = f"x = {two_dp(root1)}, {two_dp(root2)}"
            q=f"Solve {a}x² + {b}x + {c} = 0."
            distract=[f"x = {two_dp(root1)}", f"x = {two_dp(root2)}", f"x = {two_dp(-b/(2*a))}"]
            options, idx = mcq_options(ans, distract)
            exp=f"Use quadratic formula x = (-b ± √Δ)/(2a), Δ={D}. Roots: {two_dp(root1)}, {two_dp(root2)}."
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_ratio_prop(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        a=rnd_int(2,12); b=rnd_int(2,12); x=rnd_int(2,12)
        # a:b = x:? -> ? = b*x/a
        unknown = b*x/a
        if not approx_equal(unknown, int(unknown)):
            # make divisible
            a=b
            unknown = x
        q=f"In the proportion {a}:{b} = {x}:k, find k."
        ans=int(unknown)
        distract=[ans+1, ans-1 if ans>1 else ans+2, ans+2]
        options, idx = mcq_options(ans, distract)
        exp=f"a:b = x:k ⇒ k = (b·x)/a = {b}·{x}/{a} = {ans}."
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_factorisation(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        r = rnd_int(-5,5)
        while r==0: r=rnd_int(-5,5)
        # Build cubic with (x - r) factor and simple quadratic factor
        p = rnd_choice([1,1,1,2])
        q = rnd_choice([-3,-2,-1,1,2,3])
        # polynomial: (x - r)(x^2 + p x + q)
        # Expand: x^3 + (p - r)x^2 + (q - pr) x - rq
        A=1
        B=p-r
        C=q - p*r
        D= -r*q
        qtext=f"Factorise completely: x³ + {B}x² + {C}x {('+' if D>=0 else '')}{D}."
        ans=f"(x - {r}) (x² + {p}x {('+' if q>=0 else '')}{q})"
        distract=[f"(x + {r}) (x² + {p}x {('+' if q>=0 else '')}{q})",
                  f"(x - {r}) (x² + {p+1}x {('+' if q>=0 else '')}{q})",
                  f"(x - {r}) (x² + {p}x {('+' if q-1>=0 else '')}{q-1})"]
        options, idx = mcq_options(ans, distract, shuffle=True)
        exp=f"By Factor Theorem, x={r} is a root ⇒ (x-{r}) is a factor. Divide to get the quadratic factor x² + {p}x + {q}."
        qs.append(dict(question=qtext, options=options, correct=idx, explanation=exp, difficulty="hard"))
    return qs

def gen_matrices(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        a,b,c,d=[rnd_int(-5,9) for _ in range(4)]
        e,f,g,h=[rnd_int(-5,9) for _ in range(4)]
        typ=rnd_choice(["add","scalar","mul"])
        if typ=="add":
            q=f"Compute A+B where A=[[{a},{b}],[{c},{d}]] and B=[[{e},{f}],[{g},{h}]]."
            ans=f"[[{a+e},{b+f}],[{c+g},{d+h}]]"
            distract=[f"[[{a-e},{b-f}],[{c-g},{d-h}]]",
                      f"[[{a+e},{b+f}],[{c+g},{d-h}]]",
                      f"[[{a-e},{b-f}],[{c+g},{d+h}]]"]
            exp="Matrix addition is element-wise; both must be 2×2 and compatible."
        elif typ=="scalar":
            k=rnd_int(2,5)
            q=f"Compute {k}A where A=[[{a},{b}],[{c},{d}]]."
            ans=f"[[{k*a},{k*b}],[{k*c},{k*d}]]"
            distract=[f"[[{k*a},{b}],[{c},{k*d}]]",
                      f"[[{a},{k*b}],[{k*c},{d}]]",
                      f"[[{k*a},{k*b}],[{c},{d}]]"]
            exp="Scalar multiplication multiplies every entry by k."
        else:
            # multiplication A*B
            x11=a*e + b*g; x12=a*f + b*h; x21=c*e + d*g; x22=c*f + d*h
            q=f"Compute A×B where A=[[{a},{b}],[{c},{d}]] and B=[[{e},{f}],[{g},{h}]]."
            ans=f"[[{x11},{x12}],[{x21},{x22}]]"
            distract=[f"[[{e*a},{f*a}],[{g*c},{h*c}]]",
                      f"[[{a+e},{b+f}],[{c+g},{d+h}]]",
                      f"[[{x11},{x21}],[{x12},{x22}]]"]
            exp="(A×B)_{ij} = row_i(A) · col_j(B)."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_ap_gp(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        typ=rnd_choice(["AP_nth","AP_sum","GP_nth","GP_sum"])
        if typ=="AP_nth":
            a=rnd_int(-10,20); d=rnd_int(1,10); m=rnd_int(5,20)
            ans=a + (m-1)*d
            q=f"In an AP with first term a={a} and common difference d={d}, find the {m}th term."
            distract=[ans+d, ans-d, a+(m-2)*d]
            exp=f"Tₙ = a + (n-1)d ⇒ T_{m} = {a} + ({m}-1){d} = {ans}."
        elif typ=="AP_sum":
            a=rnd_int(1,15); d=rnd_int(1,9); m=rnd_int(5,20)
            Sn = m/2*(2*a + (m-1)*d)
            q=f"Find S_{m} of AP with a={a}, d={d}."
            ans=two_dp(Sn)
            distract=[two_dp(Sn+d), two_dp(Sn-d), two_dp((m)*(a + a+(m-1)*d)/2 + rnd_choice([-1,1]))]
            exp=f"Sₙ = n/2 [2a + (n-1)d] ⇒ S_{m} = {m}/2[2({a}) + ({m}-1){d}] = {two_dp(Sn)}."
        elif typ=="GP_nth":
            a=rnd_int(1,9); r=rnd_choice([2,3,0.5])
            m=rnd_int(3,7)
            T = a*(r**(m-1))
            q=f"In a GP with a={a}, r={r}, find T_{m}."
            ans=two_dp(T)
            distract=[two_dp(T*r), two_dp(T/r), two_dp(a*(r**m))]
            exp=f"Tₙ = a·r^(n-1) ⇒ T_{m} = {a}·({r})^{m-1} = {two_dp(T)}."
        else:
            a=rnd_int(1,5); r=rnd_choice([2,3,0.5]); m=rnd_int(3,6)
            if r==1:
                S=m*a
            else:
                S = a*(r**m - 1)/(r-1)
            q=f"Find S_{m} of GP with a={a}, r={r}."
            ans=two_dp(S)
            distract=[two_dp(S*(1+r)), two_dp(S/r), two_dp(a*(r**(m-1)))]
            exp=f"Sₙ = a((r^n - 1)/(r - 1)) for r≠1 ⇒ {two_dp(S)}."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_coordinate_geometry(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        typ=rnd_choice(["midpoint","slope_intercept","reflection","section"])
        if typ=="midpoint":
            x1,y1=rnd_int(-10,10), rnd_int(-10,10)
            x2,y2=rnd_int(-10,10), rnd_int(-10,10)
            mx,my=(x1+x2)/2,(y1+y2)/2
            q=f"Find midpoint of A({x1},{y1}) and B({x2},{y2})."
            ans=f"({two_dp(mx)}, {two_dp(my)})"
            distract=[f"({x1+x2}, {y1+y2})", f"({two_dp(mx)},{y1+y2})", f"({x1+x2},{two_dp(my)})"]
            exp="Midpoint = ((x1+x2)/2 , (y1+y2)/2)."
        elif typ=="slope_intercept":
            m=rnd_choice([-3,-2,-1,0,1,2,3]); c=rnd_int(-5,5)
            q=f"What is the y-intercept of the line y={m}x {('+' if c>=0 else '')}{c}?"
            ans=c
            distract=[c+1, c-1, -c]
            exp="In y=mx+c, y-intercept is c."
        elif typ=="reflection":
            x,y=rnd_int(-6,6), rnd_int(-6,6)
            line=rnd_choice(["x=0","y=0","origin","x=a","y=a"])
            a=rnd_int(-5,5)
            if line=="x=0": ans=f"({-x},{y})"; exp="Reflect in y-axis (x=0): (x,y)→(-x,y)."
            elif line=="y=0": ans=f"({x},{-y})"; exp="Reflect in x-axis (y=0): (x,y)→(x,-y)."
            elif line=="origin": ans=f"({-x},{-y})"; exp="Reflect in origin: (x,y)→(-x,-y)."
            elif line=="x=a": ans=f"({2*a - x},{y})"; exp=f"Reflect in x={a}: new x = 2a - x."
            else:
                ans=f"({x},{2*a - y})"; exp=f"Reflect in y={a}: new y = 2a - y."
            q=f"Reflect point P({x},{y}) in the line {line.replace('a', str(a)) if 'a' in line else line}."
            distract=[f"({x},{y})", f"({-x},{-y})", f"({y},{x})"]
        else:
            x1,y1=rnd_int(-6,6), rnd_int(-6,6)
            x2,y2=rnd_int(-6,6), rnd_int(-6,6)
            k1=rnd_int(1,5); k2=rnd_int(1,5)
            X = (k1*x2 + k2*x1)/(k1+k2); Y=(k1*y2 + k2*y1)/(k1+k2)
            q=f"Point divides A({x1},{y1}) and B({x2},{y2}) internally in ratio {k1}:{k2}. Find its coordinates."
            ans=f"({two_dp(X)}, {two_dp(Y)})"
            distract=[f"({two_dp((x1+x2)/2)}, {two_dp((y1+y2)/2)})",
                      f"({two_dp((k1*x1+k2*x2)/(k1+k2))}, {two_dp((k1*y1+k2*y2)/(k1+k2))})",
                      f"({x1},{y1})"]
            exp="Section formula (internal): ((m x2 + n x1)/(m+n), (m y2 + n y1)/(m+n))."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_geometry(n=20)->List[Dict]:
    # Conceptual MCQs on Similarity/Loci/Circles/Constructions
    items=[]
    # Similarity
    items += [
        ("If two triangles are similar, the ratio of their areas equals the square of the ratio of corresponding sides.",
         "True",
         ["False"],
         "Areas are proportional to squares of corresponding sides."),
        ("In similar triangles, corresponding angles are equal and corresponding sides are proportional.",
         "True", ["False"], "Definition of similarity."),
        ("By AA criterion, two triangles are similar if two angles are equal respectively.",
         "True", ["False"], "AA is sufficient for similarity.")
    ]
    # Loci
    items += [
        ("The locus of a point equidistant from two intersecting lines is the angle bisectors of the lines.",
         "True", ["False"], "Both bisectors are loci."),
        ("The locus of points at a fixed distance from a fixed point is a straight line.",
         "False", ["True"], "It is a circle with that centre.")
    ]
    # Circles
    items += [
        ("Angle subtended by an arc at the centre is twice the angle subtended at the circumference in the same segment.",
         "True", ["False"], "Standard circle theorem."),
        ("Opposite angles of a cyclic quadrilateral are supplementary.",
         "True", ["False"], "Sum is 180°."),
        ("The tangent at any point of a circle is parallel to the radius at that point.",
         "False", ["True"], "It is perpendicular, not parallel."),
    ]
    # Constructions - conceptual
    items += [
        ("From a point outside a circle, two tangents drawn to the circle are equal in length.",
         "True", ["False"], "Tangents from an external point are equal."),
        ("To draw tangents from an external point, we use the fact that the radius to the point of contact is perpendicular to the tangent.",
         "True", ["False"], "Construction uses right angle at contact.")
    ]
    qs=[]
    for _ in range(n):
        stem, correct, wrongs, exp = rnd_choice(items)
        distract = wrongs + ["Cannot be determined", "Both A and B"]
        options, idx = mcq_options(correct, distract)
        qs.append(dict(question=stem, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_mensuration(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        typ=rnd_choice(["cylinder","cone","sphere"])
        if typ=="cylinder":
            r=rnd_int(3,10); h=rnd_int(5,20)
            TSA = 2*math.pi*r*(r+h)
            V = math.pi*r*r*h
            which=rnd_choice(["TSA","V"])
            if which=="TSA":
                q=f"Find total surface area of a right circular cylinder with r={r} cm, h={h} cm. (Use π=3.14)"
                ans=round(2*3.14*r*(r+h),2)
                distract=[round(TSA*0.9,2), round(TSA*1.1,2), round(2*3.14*r*h,2)]
                exp="TSA = 2πr(r+h)."
            else:
                q=f"Find volume of a right circular cylinder with r={r} cm, h={h} cm. (Use π=3.14)"
                ans=round(3.14*r*r*h,2)
                distract=[round(V*0.9,2), round(V*1.1,2), round(2*3.14*r*h,2)]
                exp="V = πr²h."
        elif typ=="cone":
            r=rnd_int(3,10); h=rnd_int(5,20)
            l=math.sqrt(r*r + h*h)
            CSA= math.pi*r*l
            V = math.pi*r*r*h/3
            which=rnd_choice(["CSA","V"])
            if which=="CSA":
                q=f"Find curved surface area of a right circular cone with r={r} cm, h={h} cm. (Use π=3.14)"
                ans=round(3.14*r*l,2)
                distract=[round(CSA*0.9,2), round(CSA*1.1,2), round(3.14*r*h,2)]
                exp="CSA = π r l where l = √(r²+h²)."
            else:
                q=f"Find volume of a right circular cone with r={r} cm, h={h} cm. (Use π=3.14)"
                ans=round(3.14*r*r*h/3,2)
                distract=[round(V*0.9,2), round(V*1.1,2), round(3.14*r*r*h,2)]
                exp="V = (1/3)πr²h."
        else:
            r=rnd_int(3,12)
            S=4*math.pi*r*r
            V=4/3*math.pi*r*r*r
            which=rnd_choice(["SA","V"])
            if which=="SA":
                q=f"Find surface area of a sphere of radius {r} cm. (Use π=3.14)"
                ans=round(4*3.14*r*r,2)
                distract=[round(S*0.9,2), round(S*1.1,2), round(3.14*r*r,2)]
                exp="SA = 4πr²."
            else:
                q=f"Find volume of a sphere of radius {r} cm. (Use π=3.14)"
                ans=round(4/3*3.14*r*r*r,2)
                distract=[round(V*0.9,2), round(V*1.1,2), round(3.14*r*r*r,2)]
                exp="V = (4/3)πr³."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_trigonometry(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        typ=rnd_choice(["identity","height"])
        if typ=="identity":
            A=rnd_choice([0,30,45,60])
            which=rnd_choice(["sin2+cos2","1+tan2","1+cot2"])
            if which=="sin2+cos2":
                q=f"Evaluate sin²{A}° + cos²{A}°."
                ans=1
                distract=[0,2, rnd_choice([0.5,1.5])]
                exp="sin²A + cos²A = 1."
            elif which=="1+tan2":
                q=f"Evaluate 1 + tan²{A}°."
                ans=two_dp(1 + (math.tan(math.radians(A)))**2)
                distract=[two_dp((math.tan(math.radians(A)))**2),
                          two_dp(1/(math.cos(math.radians(A)))**2 - 1),
                          1]
                exp="1 + tan²A = sec²A."
            else:
                # 1 + cot²A = cosec²A ; avoid A=0
                A = rnd_choice([30,45,60])
                q=f"Evaluate 1 + cot²{A}°."
                cot = 1/math.tan(math.radians(A))
                ans=two_dp(1 + cot**2)
                distract=[two_dp(cot**2), 1, two_dp(1 + (1/math.sin(math.radians(A)))**2)]
                exp="1 + cot²A = cosec²A."
        else:
            # Heights & distances
            h=rnd_int(10,60); d=rnd_int(10,80)
            angle = rnd_choice([30,45,60])
            # For a tower of height h observed from distance x: tan θ = h/x ⇒ x = h / tan θ
            x = round(h / math.tan(math.radians(angle)),2)
            q=f"A tower of height {h} m is observed at an angle of elevation {angle}°. Find the horizontal distance from the observer to the tower base."
            ans=x
            distract=[round(x*0.8,2), round(x*1.2,2), h]
            exp=f"tan θ = opposite/adjacent = h/x ⇒ x = h/ tan θ = {h}/tan({angle}°) = {x} m."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="medium"))
    return qs

def gen_statistics(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        arr = [rnd_int(1,30) for _ in range(rnd_int(5,9))]
        arr.sort()
        typ=rnd_choice(["mean","median","mode"])
        if typ=="mean":
            q=f"Find mean of the data: {arr}."
            ans=two_dp(sum(arr)/len(arr))
            distract=[two_dp(ans+1), two_dp(ans-1), arr[len(arr)//2]]
            exp="Mean = (sum of observations)/(number of observations)."
        elif typ=="median":
            q=f"Find median of the data: {arr}."
            n=len(arr)
            if n%2: med=arr[n//2]
            else: med=(arr[n//2 -1] + arr[n//2])/2
            ans=two_dp(med)
            distract=[arr[0], arr[-1], two_dp(sum(arr)/len(arr))]
            exp="Median is middle value (or average of two middle values)."
        else:
            # ensure a mode exists by injecting duplicate
            x=rnd_choice(arr)
            arr.append(x); arr.sort()
            counts = {v:arr.count(v) for v in set(arr)}
            mode=max(counts, key=counts.get)
            q=f"Find mode of the data: {arr}."
            ans=mode
            distract=[arr[0], arr[-1], rnd_choice(list(set(arr)-{mode}))]
            exp="Mode is most frequent observation."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

def gen_probability(n=20)->List[Dict]:
    qs=[]
    for _ in range(n):
        typ=rnd_choice(["die","coin","cards_simple"])
        if typ=="die":
            k=rnd_choice([1,2,3,4,5,6])
            q=f"A fair die is rolled. Probability of getting {k}?"
            ans=nice_fraction(1,6)
            distract=[nice_fraction(1,3), nice_fraction(1,2), nice_fraction(2,6)]
            exp="Each face equally likely ⇒ P = 1/6."
        elif typ=="coin":
            m=rnd_choice([1,2,3])
            if m==1:
                q="A fair coin is tossed. Probability of getting a head?"
                ans="1/2"; distract=["1/3","1/4","2/3"]; exp="Two outcomes ⇒ 1/2."
            else:
                q=f"A fair coin is tossed {m} times. Probability of exactly 1 head?"
                ans=nice_fraction(m, 2**m)  # C(m,1)/2^m = m/2^m
                distract=[nice_fraction(1,2**m), nice_fraction(2,2**m), nice_fraction(m-1,2**m)]
                exp=f"P = C({m},1)/2^{m} = {m}/{2**m}."
        else:
            # simple red cards from standard 52 deck
            q="A card is drawn from a standard deck. Probability it is a red card?"
            ans="1/2"
            distract=["1/4","13/52","2/3"]
            exp="26 red out of 52 ⇒ 1/2."
        options, idx = mcq_options(ans, distract)
        qs.append(dict(question=q, options=options, correct=idx, explanation=exp, difficulty="easy"))
    return qs

# ------------------------------
# Topic Map (exactly your Class 10 Maths syllabus headings)
# ------------------------------
TOPICS: Dict[str, Callable[[int], List[Dict]]] = {
    # 1. Commercial Maths
    "Goods and Services Tax (GST)": gen_gst,
    "Banking (Recurring Deposit)": gen_banking_rd,
    "Shares and Dividends": gen_shares_dividends,

    # 2. Algebra
    "Linear Inequations": gen_linear_inequations,
    "Quadratic Equations": gen_quadratic_eq,
    "Ratio and Proportion": gen_ratio_prop,
    "Factorisation of Polynomials (≤ degree 3)": gen_factorisation,
    "Matrices (2×2 operations)": gen_matrices,
    "Arithmetic & Geometric Progressions": gen_ap_gp,

    # 2(vii) Coordinate Geometry
    "Coordinate Geometry": gen_coordinate_geometry,

    # 3. Geometry (Similarity, Loci, Circles, Constructions - conceptual MCQs)
    "Geometry (Similarity/Loci/Circles/Constructions)": gen_geometry,

    # 4. Mensuration
    "Mensuration (Cylinder/Cone/Sphere)": gen_mensuration,

    # 5. Trigonometry
    "Trigonometry (Identities; Heights & Distances)": gen_trigonometry,

    # 6. Statistics
    "Statistics (Mean/Median/Mode)": gen_statistics,

    # 7. Probability
    "Probability (single-event)": gen_probability,
}

# ------------------------------
# Quiz Engine
# ------------------------------
def generate_topic_quiz(topic: str, num_questions: int = 20) -> List[Dict]:
    """Generate 20 MCQs for a chosen topic using its generator."""
    gen = TOPICS.get(topic)
    if not gen:
        return []
    return gen(num_questions)

# ------------------------------
# UI
# ------------------------------
st.title(" Class 10 Mathematics Topic-wise Quiz Generator")
st.caption("Select **Class → Subject → Topic** and generate a 20-question auto MCQ quiz aligned with your syllabus.")

# Sidebar: Class & Subject
class_name = st.sidebar.selectbox("Class", ["10th"], index=0)
subject = st.sidebar.selectbox("Subject", ["Mathematics"], index=0)

# Topic list
topic = st.selectbox(
    "Choose Topic",
    list(TOPICS.keys()),
    index=0,
    help="Pick any topic from the Class 10 Maths syllabus to generate a 20-question quiz."
)

colA, colB = st.columns([1,1])
with colA:
    num_q = st.slider("Number of Questions", 10, 20, 20, step=1)
with colB:
    difficulty_hint = st.selectbox("Difficulty Mix (hint only)", ["Mixed"], index=0, help="Generators already vary difficulty where applicable.")

if st.button("🎯 Generate Quiz", type="primary", use_container_width=True):
    quiz = generate_topic_quiz(topic, num_q)
    if not quiz:
        st.error("No generator found for this topic.")
    else:
        st.success(f"Generated {len(quiz)} questions for: {topic}")
        for i, q in enumerate(quiz, start=1):
            with st.expander(f"Q{i}. {q['question']}"):
                choice = st.radio("Options", q["options"], index=None, key=f"q_{i}")
                if st.button("Show Answer & Explanation", key=f"show_{i}"):
                    correct_text = q["options"][q["correct"]]
                    if choice is not None and str(choice) == str(correct_text):
                        st.success(f"✅ Correct! Answer: {correct_text}")
                    else:
                        st.warning(f"Answer: {correct_text}")
                    st.info(f"💡 {q['explanation']}")

st.sidebar.markdown("---")
st.sidebar.info("Tips: Use a timer, attempt without hints, then reveal answers and read explanations. Practice regularly!")

