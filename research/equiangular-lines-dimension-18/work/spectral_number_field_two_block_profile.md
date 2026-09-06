# Deferred two-block profile

The [prepared script](spectral_number_field_two_block_profile.py) was written for the four allowed deletion types of source 126 and six types of source 660. It has not been executed, has no output certificate, and contributes no exclusion to any summary. Its execution and assertions remain unverified.

The proposed calculation uses the special minimal-polynomial form \(m=(x+5)(x-11)q\), where \(q\) is a simple irreducible factor of degree \(d\). With \(B(x)=m(x)(xI-S)^{-1}\), an off-diagonal entry has degree \(d\) and leading coefficient \(s=S_{ab}\). A certified degree-less-than-\(d\) root \(\gamma_{ij}^2\equiv h_i h_j\pmod q\) would therefore give

\[
B_{ab}(x)=s q(x)+\eta\gamma_{ij}(x),
\qquad s,\eta\in\{1,-1\}.
\]

One common pair \((s,\eta)\) must pass both two-by-two PSD tests obtained by evaluating \(B/m'\) at \(-5\) and 11. Comparing the next coefficient also gives

\[
(S^2)_{ab}=6s+\eta[x^{d-1}]\gamma_{ij},
\]

which must be an odd integer between \(-57\) and 57. The draft includes checks of the full mod-two polynomial identity and of cross-pair root consistency before interpreting any switched signs. A failed same-type pair would cap that type's multiplicity at one, rather than delete it.

Before this planned profile ran, the independently verified [projection-frame condition](spectral_number_field_projection_frame.md) excluded both target parents. The draft is retained as a possible approach for other spectra with the same minimal-polynomial form. No further computation was spent on these already excluded targets.
