(* Exact symbolic checks for identities in arXiv:2206.04267v2, section 3. *)
ClearAll[x, y, a, b, alpha, beta];
den = Expand[(x - 22) (x - 2) (x + 6) (x + 8)];
Print["m(x)=", den];

(* Resolvent formula on the four spectral/isotypic pieces.  j and k are
   eigenvalues of J_60 and I_3\[CircleTimes]J_20, respectively. *)
resNum[lam_, j_, k_] := Expand[(x - 22) (x + 8) (lam + x + 4) +
    (9 x + 82) j + (x - 22) k];
Print["residual lambda=2: ", Factor[resNum[2, 0, 0] - den/(x - 2)]];
Print["residual lambda=-6: ", Factor[resNum[-6, 0, 0] - den/(x + 6)]];
Print["residual lambda=-8: ", Factor[resNum[-8, 0, 20] - den/(x + 8)]];
Print["residual lambda=22: ", Factor[resNum[22, 60, 20] - den/(x - 22)]];

(* The scalar part of the Schur complement in Lemma 5squares. *)
q = 10 (x + 6)/((x - 22) (x + 8));
r = (9 x + 82)/((x - 22) (x + 8));
s0 = 10/((x - 12) (x - 2) (x + 6));
(* Here 1^T u=10 and 1^T1=20; the term involving u^T H^-1 u is
   intentionally left out. *)
scalar = Together[(x + 4) + q -
    (2 r 10/(x + 6) + 20 r^2/(x + 6) - s0 (10 + 20 r)^2)];
p4 = (x^4 + 6 x^3 - 102 x^2 - 1016 x - 2604)/
   ((x - 12) (x + 6) (x + 8));
Print["Schur scalar residual: ", Factor[scalar - p4]];

(* Lemma 21 congruence. *)
poly21 = Expand[(x + 2) (x^5 + 10 x^4 - 88 x^3 - 1444 x^2 -
       5468 x - 4656) - (x - 12) (x + 8) (alpha - (x + 4) beta)];
rem21 = Expand[PolynomialRemainder[poly21, (x + 6)^2, x]];
eq21 = Factor /@ (Coefficient[rem21 /. x -> y - 6, y, #] & /@ {0, 1});
Print["Lemma21 equations: ", eq21];
Print["Lemma21 solve: ", Solve[Thread[eq21 == 0], {alpha, beta}]];

(* Lemma 22 congruence. *)
f = x^5 + 6 x^4 - (a + 94) x^3 + (2 a + b - 950) x^2 +
   (104 a - 4 b - 2704) x + 192 a - 96 b - 1248;
g = x^3 + 10 x^2 + (a + 22) x + 2 a - b + 18;
rem22 = Expand[PolynomialRemainder[Expand[f g], (x + 6)^2, x]];
eq22 = Factor /@ (Coefficient[rem22 /. x -> y - 6, y, #] & /@ {0, 1});
Print["Lemma22 equations: ", eq22];
Print["Lemma22 Groebner basis: ", Factor /@ GroebnerBasis[eq22, {a, b}]];

(* Cauchy-Schwarz endpoint: the rational first term is 5 at x=-6 after
   multiplying by (x+6), as used in Lemma 5squares. *)
Print["omega first-term limit at -6: ",
  Limit[(x^4 + 6 x^3 - 102 x^2 - 1016 x - 2604)/((x - 12) (x + 8)), x -> -6]];
Print["DONE"];
