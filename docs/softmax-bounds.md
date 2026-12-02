# Numerical probability bounds

Given logits z, the stable implementation uses exp(z−max(z)). This avoids overflow for ordinary finite logits and leaves the probability distribution invariant under a common shift (subject to floating-point rounding).

If n≥2 and d is the gap between the two largest logits, including zero for a tie,

$$
\frac{1}{1+(n-1)e^{-d}} \le p_{\max} \le \frac{1}{1+e^{-d}}.
$$

The upper bound uses only the runner-up term; the lower uses the largest possible contribution from all other terms. In the two-class case they coincide. `softmax_top_bounds(n, d)` evaluates those bounds without constructing n logits. `softmax(logits)` and `sigmoid(x)` provide numeric references. A rounded float is not an interval arithmetic certificate; consumers should not eliminate a candidate on a difference of a few ULPs. 
