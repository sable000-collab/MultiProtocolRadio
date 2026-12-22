"""First-order DC loss, positive distribution path only. Run with Python 3."""
loads = {53.3: ("U3", 32.68), 71.7: ("U6", 14.38),
         202.3: ("U4", 30.93), 355.7: ("U5", 25.38)}
source = 277.0  # effective x of the output via bank in mm
current = 0.300  # A per branch
for temp in (20, 70):
    rho = .01724 * (1 + .00393 * (temp - 20))  # ohm mm²/m
    for x, (ref, length) in loads.items():
        # Each load contributes to the drop along the common length.
        shared = sum(min(abs(x-source), abs(y-source)) for y in loads
                     if (x-source)*(y-source) > 0)
        mv = current * rho * (shared/(5*.0152) + length/(1.85*.035))
        print(f"{ref} at {temp} C: {mv:.2f} mV")
